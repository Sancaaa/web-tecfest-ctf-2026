import subprocess

def run_query(sql):
    cmd = ['docker', 'compose', 'exec', '-T', 'db', 'mysql', '-uctfd', '-pctfd', 'ctfd', '-e', sql]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.stdout, res.stderr

if __name__ == '__main__':
    sql = """
    UPDATE config SET value = '/themes/tecart/static/img/favicon.png' WHERE `key` = 'ctf_small_icon';
    UPDATE config SET value = 'TecFest CyberSecurity' WHERE `key` = 'ctf_name';
    UPDATE pages SET title = 'TecFest CyberSecurity' WHERE route = 'index';
    SELECT id, `key`, value FROM config WHERE `key` IN ('ctf_name', 'ctf_small_icon', 'ctf_logo', 'ctf_theme');
    SELECT id, title, route FROM pages WHERE route = 'index';
    """
    stdout, stderr = run_query(sql)
    print("STDOUT:\n", stdout)
    if stderr:
        print("STDERR:\n", stderr)

    cmd_redis = ['docker', 'compose', 'exec', '-T', 'cache', 'redis-cli', 'FLUSHALL']
    res_redis = subprocess.run(cmd_redis, capture_output=True, text=True)
    print("REDIS FLUSHALL:", res_redis.stdout)
