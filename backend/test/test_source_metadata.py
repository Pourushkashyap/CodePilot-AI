import unittest
from unittest.mock import patch

from services.source_metadata import (
    sources_for_cache_save,
    sources_for_result,
    sources_from_chunks,
)
from services.streaming import stream_text


def _collect_stream(text, sources, chunk_size=12):
    class ImmediateAwaitable:
        def __await__(self):
            if False:
                yield None
            return None

    async def collect():
        frames = []
        stream = stream_text(text, chunk_size=chunk_size, delay=0, sources=sources)
        while True:
            try:
                frame = stream.__anext__().send(None)
            except StopIteration as completed:
                frames.append(completed.value)
            except StopAsyncIteration:
                break
        return frames

    with patch("asyncio.sleep", return_value=ImmediateAwaitable()):
        try:
            collect().send(None)
        except StopIteration as completed:
            return completed.value


class SourceMetadataTests(unittest.TestCase):
    def setUp(self):
        self.chunk = {
            "relative_path": "backend/services/query_executor.py",
            "name": "execute_query",
            "chunk_type": "function",
            "line_start": 8,
            "line_end": 75,
        }
        self.expected_source = {
            "file": "backend/services/query_executor.py",
            "name": "execute_query",
            "type": "function",
            "line_start": 8,
            "line_end": 75,
        }

    def test_fresh_and_cached_results_have_same_source_structure(self):
        fresh = sources_for_result(
            {"cache_hit": False, "retrieved_chunks": [self.chunk]}
        )
        cached = sources_for_result(
            {"cache_hit": True, "sources": [self.expected_source]}
        )

        self.assertEqual(fresh, [self.expected_source])
        self.assertEqual(cached, fresh)

    def test_cache_hit_returns_saved_sources_without_inventing_metadata(self):
        saved = {
            "file": "src/legacy.py",
            "name": "legacy_fn",
            "type": "function",
        }

        sources = sources_for_result({"cache_hit": True, "sources": [saved]})

        self.assertEqual(
            sources,
            [
                {
                    **saved,
                    "line_start": None,
                    "line_end": None,
                }
            ],
        )

    def test_new_cache_source_records_keep_file_paths_and_line_references(self):
        self.assertEqual(sources_from_chunks([self.chunk]), [self.expected_source])
        self.assertEqual(
            sources_for_cache_save({"retrieved_chunks": [self.chunk]}),
            [self.expected_source],
        )

    def test_stream_emits_one_sources_event_after_unchanged_answer_chunks(self):
        answer = "Answer text remains unchanged."
        frames = _collect_stream(answer, [self.expected_source], chunk_size=7)

        answer_frames = [frame for frame in frames if frame.startswith("data: ")]
        source_frames = [frame for frame in frames if frame.startswith("event: sources\n")]

        self.assertEqual(
            "".join(frame[6:-2] for frame in answer_frames),
            answer,
        )
        self.assertEqual(len(source_frames), 1)
        self.assertIn('"file": "backend/services/query_executor.py"', source_frames[0])
        self.assertIn('"line_start": 8', source_frames[0])
        self.assertIn('"line_end": 75', source_frames[0])
        self.assertEqual(frames[-1], "event: done\ndata: END\n\n")

    def test_stream_without_sources_emits_one_empty_sources_event(self):
        frames = _collect_stream("No citations.", [], chunk_size=5)

        source_frames = [frame for frame in frames if frame.startswith("event: sources\n")]

        self.assertEqual(len(source_frames), 1)
        self.assertEqual(source_frames[0], "event: sources\ndata: []\n\n")
        self.assertEqual(frames[-1], "event: done\ndata: END\n\n")


if __name__ == "__main__":
    unittest.main()
