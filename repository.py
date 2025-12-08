import pyodbc

class TrailRepository:
    def __init__(self):
        # CONNECT TO YOUR DOCKER DATABASE
        self.conn_str = (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=localhost;" 
            "DATABASE=master;"
            "UID=sa;"
            "PWD=Student1234!;"
            "TrustServerCertificate=yes;"
        )

    def get_connection(self):
        return pyodbc.connect(self.conn_str)

    def get_all_trails(self):
        trails = []
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("EXEC CW2.sp_GetTrails")
            columns = [column[0] for column in cursor.description]
            for row in cursor.fetchall():
                trails.append(dict(zip(columns, row)))
            conn.close()
        except Exception as e:
            print(f"Database error: {e}")
            raise e
        return trails

    def get_trail_by_id(self, trail_id):
        result = {}
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # 1. Get Trail Details
            cursor.execute("SELECT * FROM CW2.TRAIL WHERE TrailID = ?", trail_id)
            columns = [column[0] for column in cursor.description]
            row = cursor.fetchone()
            if row:
                result = dict(zip(columns, row))

                # 2. Get Waypoints for this trail
                cursor.execute("SELECT * FROM CW2.WAYPOINT WHERE TrailID = ? ORDER BY SequenceNum", trail_id)
                wp_columns = [column[0] for column in cursor.description]
                waypoints = []
                for wp_row in cursor.fetchall():
                    waypoints.append(dict(zip(wp_columns, wp_row)))

                result['waypoints'] = waypoints

            conn.close()
        except Exception as e:
            print(f"Database error: {e}")
            raise e
        return result