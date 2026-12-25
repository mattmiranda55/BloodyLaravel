"""Measures the applications that setup.sh built, and writes results/SCENARIO.json. See README.md.

usage: run.py [two-cores|one-core] [--seconds 8] [--rounds 3] [--out FILE]
"""
import argparse, getpass, grp, json, os, re, signal, statistics, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get('WORK', HERE / 'work')).resolve()
ROUTES = ['/api/json', '/api/users/500', '/api/users', '/page']
CONNECTIONS = 32
# Four cores: the application's, the database's, and one that runs wrk.
CORES = {'two-cores': ('0,1', '2,3', '3'), 'one-core': ('0', '1,2', '3')}


def configs():
    root = os.geteuid() == 0
    values = {'@WORK@': str(WORK), '@USER@': 'user root;' if root else '', '@NAME@': getpass.getuser(), '@GROUP@': grp.getgrgid(os.getegid()).gr_name}
    for name in ('nginx.conf', 'fpm.conf'):
        text = (HERE / 'config' / name).read_text()
        for key, value in values.items():
            text = text.replace(key, value)
        (WORK / 'run' / name).write_text(text)


def applications(scenario):
    """Each application's port, and the directory and command of each of its processes."""
    two = scenario == 'two-cores'
    fpm = next(name for name in ('php-fpm8.4', 'php-fpm8.3', 'php-fpm') if subprocess.run(['which', name], capture_output=True).returncode == 0)
    nginx = (WORK, ['nginx', '-c', f'{WORK}/run/nginx.conf'])
    blood = lambda port: (WORK / 'blood/skeleton', ['../app', 'serve', '--port', str(port)])
    return {
        'php': (19001, [(WORK, [fpm, *(['-R'] if os.geteuid() == 0 else []), '-y', f'{WORK}/run/fpm.conf']), nginx]),
        'octane': (19004, [(WORK / 'octane', ['php', 'artisan', 'octane:frankenphp', '--port=19004', '--admin-port=19005', f'--workers={8 if two else 4}'])]),
        'rust': (19003, [(WORK / 'rust', ['./target/release/laravel-rust-skeleton', 'serve', '--port', '19003'])]),
        # A Blood process handles one request at a time, so on two cores there are four behind nginx.
        'blood': (19002, [*map(blood, (19101, 19102, 19103, 19104)), nginx]) if two else (19101, [blood(19101)]),
    }


def tree(pid):
    children = {}
    for p in filter(str.isdigit, os.listdir('/proc')):
        try:
            children.setdefault(int(Path(f'/proc/{p}/stat').read_text().rsplit(')', 1)[1].split()[1]), []).append(int(p))
        except OSError:
            continue
    found, todo = [], [pid]
    while todo:
        found.append(todo.pop())
        todo += children.get(found[-1], [])
    return found


def memory(processes):
    """The proportional share of memory of the processes and their children, in MB."""
    total = 0
    for pid in {q for p in processes for q in tree(p.pid)}:
        try:
            total += int(re.search(r'^Pss:\s+(\d+)', Path(f'/proc/{pid}/smaps_rollup').read_text(), re.M)[1])
        except (OSError, TypeError):
            pass
    return total / 1024


def core_ticks():
    lines = [line.split() for line in Path('/proc/stat').read_text().splitlines()[1:5]]
    return [(sum(map(int, v[1:9])), int(v[4]) + int(v[5])) for v in lines]


def pin_database(cores):
    """Moves a local PostgreSQL server to its cores. Its new connections inherit them."""
    env = {'PGHOST': '127.0.0.1', 'PGUSER': 'postgres', **os.environ}
    pid = int(subprocess.run(['psql', '-Atd', 'bench_blood', '-c', 'select split_part(pg_read_file(\'postmaster.pid\'), chr(10), 1)'], env=env, capture_output=True, text=True, check=True).stdout)
    for p in tree(pid):
        subprocess.run(['taskset', '-pc', cores, str(p)], capture_output=True, check=True)


def start(commands, cores, port, log):
    begun = time.perf_counter()
    processes = [subprocess.Popen(['taskset', '-c', cores, *command], cwd=cwd, stdout=log, stderr=log) for cwd, command in commands]
    while time.perf_counter() - begun < 30:
        try:
            if urllib.request.urlopen(f'http://127.0.0.1:{port}/api/json', timeout=2).status == 200:
                return processes, (time.perf_counter() - begun) * 1000
        except OSError:
            time.sleep(0.0005)
    stop(processes)
    sys.exit(f'nothing answers on port {port}: see {WORK}/logs')


def stop(processes):
    for p in processes:
        p.send_signal(signal.SIGTERM)
    for p in processes:
        p.wait(30)


def session(port):
    """The cookies of a visitor who comes back."""
    head = subprocess.run(['curl', '-s', '-D-', '-o/dev/null', f'http://127.0.0.1:{port}/page'], capture_output=True, text=True).stdout
    return '; '.join(cookie.split(';')[0] for cookie in re.findall(r'(?i)^set-cookie: (.*?)\r?$', head, re.M))


def wrk(core, port, route, seconds, cookies):
    command = ['taskset', '-c', core, 'wrk', '-t1', f'-c{CONNECTIONS}', f'-d{seconds}s', '--latency']
    command += ['-H', f'Cookie: {cookies}', '-H', 'Accept: text/html'] if route == '/page' else ['-H', 'Accept: application/json']
    out = subprocess.run([*command, f'http://127.0.0.1:{port}{route}'], capture_output=True, text=True, check=True).stdout
    ms = lambda text: float(text[:-2]) / 1000 if text.endswith('us') else float(text[:-2]) if text.endswith('ms') else float(text[:-1]) * 1000
    latency = {percent: ms(value) for percent, value in re.findall(r'^\s+(50|99)%\s+(\S+)', out, re.M)}
    bad, sockets = re.search(r'Non-2xx or 3xx responses: (\d+)', out), re.search(r'Socket errors: (.*)', out)
    return {'rps': float(re.search(r'Requests/sec:\s+([\d.]+)', out)[1]), 'p50': latency['50'], 'p99': latency['99'],
            'bad': int(bad[1]) if bad else 0, 'sock': sockets[1] if sockets else ''}


def main():
    options = argparse.ArgumentParser()
    options.add_argument('scenario', nargs='?', default='two-cores', choices=CORES)
    options.add_argument('--seconds', type=int, default=8)
    options.add_argument('--rounds', type=int, default=3)
    options.add_argument('--out', type=Path)
    options = options.parse_args()
    app_cores, database_cores, wrk_core = CORES[options.scenario]

    configs()
    pin_database(database_cores)
    results, running, cookies = {}, {}, {}
    apps = applications(options.scenario)
    try:
        with open(WORK / 'logs/servers.log', 'a') as log:
            for app, (port, commands) in apps.items():
                running[app], ms = start(commands, app_cores, port, log)
                time.sleep(1.5)
                results[app] = {'port': port, 'start_ms': ms, 'idle_mb': memory(running[app]), 'routes': {route: [] for route in ROUTES}}
                cookies[app] = session(port)
        for app, (port, _) in apps.items():
            for route in ROUTES:
                wrk(wrk_core, port, route, 2, cookies[app])
        names = list(apps)
        for i in range(options.rounds):
            for route in ROUTES:
                for app in names[i % 4:] + names[:i % 4]:
                    before = core_ticks()
                    run = wrk(wrk_core, apps[app][0], route, options.seconds, cookies[app])
                    # How busy each core was, which tells whether the application was what held it back.
                    run['cores'] = [round(1 - (b[1] - a[1]) / max(1, b[0] - a[0]), 2) for a, b in zip(before, core_ticks())]
                    results[app]['routes'][route].append(run)
                    print(f'round {i + 1}  {route:15} {app:7} {run["rps"]:9.0f} req/s', flush=True)
        for app in apps:
            results[app]['load_mb'] = memory(running[app])
    finally:
        for processes in running.values():
            stop(processes)

    out = options.out or HERE / 'results' / f'{options.scenario}.json'
    out.write_text(json.dumps(results, indent=1) + '\n')
    print(f'\n{"":15}' + ''.join(f'{app:>10}' for app in apps))
    for route in ROUTES:
        print(f'{route:15}' + ''.join(f'{statistics.median(r["rps"] for r in results[app]["routes"][route]):10.0f}' for app in apps))
    failed = sum(r['bad'] for app in results.values() for runs in app['routes'].values() for r in runs)
    print(f'failed requests: {failed}\nwrote {out}')


main()
