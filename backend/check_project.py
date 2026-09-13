from services.db import get_connection


with get_connection() as conn:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT project_id, project_name, source
            FROM projects
            WHERE project_name = 'SilentSOS'
        """)

        rows = cur.fetchall()

        print("\nSilentSOS projects:")
        print("-" * 80)

        if not rows:
            print("No SilentSOS project found.")
        else:
            for row in rows:
                print("Project ID :", row[0])
                print("Project Name:", row[1])
                print("Source      :", row[2])
                print("-" * 80)