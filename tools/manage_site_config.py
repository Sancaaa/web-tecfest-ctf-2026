import subprocess

def run_query(sql):
    cmd = ['docker', 'compose', 'exec', '-T', 'db', 'mysql', '-uctfd', '-pctfd', 'ctfd', '-e', sql]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout, res.stderr

if __name__ == '__main__':
    sql = "SELECT id, `key`, value FROM config WHERE `key` IN ('ctf_name', 'ctf_small_icon', 'ctf_logo', 'ctf_theme');"
    stdout, stderr = run_query(sql)
    print("OUTPUT:\n", stdout)
    if stderr:
        print("ERRORS:\n", stderr)
