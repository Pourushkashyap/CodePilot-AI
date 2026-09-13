from services.db import get_connection


with get_connection() as conn:
    with conn.cursor() as cur:

        # Find all SilentSOS projects
        cur.execute("""
            SELECT project_id, project_name, source
            FROM projects
            WHERE project_name = 'SilentSOS'
        """)

        projects = cur.fetchall()

        if not projects:
            print("No SilentSOS projects found.")
        else:
            print("Found SilentSOS projects:")
            for project_id, project_name, source in projects:
                print(f"  {project_id} -> {source}")

            print("\nDeleting related data...")

            for project_id, _, _ in projects:

                cur.execute(
                    "DELETE FROM chunks WHERE project_id = %s",
                    (project_id,)
                )

                cur.execute(
                    "DELETE FROM dependencies WHERE project_id = %s",
                    (project_id,)
                )

                cur.execute(
                    "DELETE FROM chat_messages WHERE project_id = %s",
                    (project_id,)
                )

                cur.execute(
                    "DELETE FROM answer_cache WHERE project_id = %s",
                    (project_id,)
                )

                cur.execute(
                    "DELETE FROM projects WHERE project_id = %s",
                    (project_id,)
                )

                print(f"Deleted project: {project_id}")

            print("\nSilentSOS cleanup completed.")