from a18_os.core import connect

def get_portfolio():
    with connect() as conn:
        return conn.execute("SELECT name, category, status, priority, next_step FROM project_portfolio ORDER BY priority DESC").fetchall()

def get_focus(limit=3):
    with connect() as conn:
        return conn.execute("SELECT name, category, next_step FROM project_portfolio WHERE status = 'ACTIVE' ORDER BY priority DESC LIMIT ?", (limit,)).fetchall()
