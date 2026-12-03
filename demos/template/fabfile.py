from fabric.api import cd, env, hide, lcd, local, put, run, sudo

# apt-get install sudo
# #adduser <username> sudo
# echo '<username> ALL=(ALL:ALL) NOPASSWD: ALL' >> /etc/sudoers
# env/bin/fab -H <host> -u <username> <command>

NAME = "mysite"
ETC_PATH = "/usr/local/etc/" + NAME
LIB_PATH = "/usr/local/lib/" + NAME
USER = env["user"]


def update():
    name = get_name()
    filename = name + ".tar.gz"
    with lcd("dist"), cd(LIB_PATH):
        put(filename, env.cwd)
        run("rm -rf " + name)
        run("tar xzf " + filename)
        run("rm " + filename)
        with cd(name):
            run("make install po")
            sudo("cp content/maintenance.html /usr/share/nginx/www")
        run(f"rm -f current && ln -s {name} current")


def config():
    with cd(f"{CURRENT_PATH}/etc/"):
        run(f"cp *.conf *.ini {ETC_PATH}")
    # sysctl
    with cd(f"{CURRENT_PATH}/etc/"):
        run(f"cp *.conf *.ini {ETC_PATH}")
    with cd("/etc/sysctl.d"):
        sudo("rm -f boc.conf")
        sudo(f"ln -s {ETC_PATH}/sysctl.conf boc.conf")
        sudo("sysctl -f boc.conf")
    # nginx
    with cd("/etc/nginx/sites-available"):
        sudo(f"rm -f {NAME}.conf")
        sudo(f"ln -s {ETC_PATH}/nginx.conf {NAME}.conf")
    with cd("/etc/nginx/sites-enabled"):
        sudo(f"rm -f {NAME}.conf")
        sudo(f"ln -s /etc/nginx/sites-available/{NAME}.conf")
    sudo("rm -f /etc/nginx/sites-enabled/default")
    sudo("/usr/sbin/nginx -s quit && sleep 5")
    sudo("/etc/init.d/uwsgi stop")
    sudo("/etc/init.d/nginx start")
    # memcached
    sudo("/etc/init.d/memcached stop")
    with cd("/etc"):
        sudo("rm -f memcached.conf")
        sudo(f"ln -s {ETC_PATH}/memcached.conf")
    sudo("/etc/init.d/memcached start")
    # uwsgi
    with cd("/etc/uwsgi/apps-available"):
        sudo(f"rm -f {NAME}.ini")
        sudo(f"ln -s {ETC_PATH}/config.ini {NAME}.ini")
    with cd("/etc/uwsgi/apps-enabled"):
        sudo(f"rm -f {NAME}.ini")
        sudo(f"ln -s /etc/uwsgi/apps-available/{NAME}.ini")
    sudo("/etc/init.d/uwsgi start")


def install():
    sudo(f"mkdir -p {ETC_PATH} {LIB_PATH}")
    sudo(f"chown -R {USER} {ETC_PATH} {LIB_PATH}")
    update()


def uninstall():
    sudo("rm -rf " + LIB_PATH)


def purge():
    uninstall()
    sudo("rm -rf " + ETC_PATH)


def reload():
    sudo("/etc/init.d/uwsgi reload")


def start():
    sudo("/etc/init.d/memcached start")
    sudo("/etc/init.d/uwsgi start")


def stop():
    sudo("/usr/sbin/nginx -s quit && sleep 5")
    sudo("/etc/init.d/nginx stop")
    sudo("/etc/init.d/uwsgi stop")
    sudo("/etc/init.d/nginx start")
    sudo("/etc/init.d/memcached stop")


def restart():
    stop()
    start()


def flush_cache():
    sudo(
        f"echo flush_all | socat unix-connect:/var/tmp/memcached-{NAME}.sock -"
    )


def cache_stats():
    with hide("output", "running"):
        stats = sudo(
            f"echo stats | socat unix-connect:/var/tmp/memcached-{NAME}.sock -"
        )
        items = dict(
            (r[1], r[2].strip())
            for r in [i.split(" ") for i in stats.split("\n")[:-1]]
        )
        c = float(items["cmd_get"])
        h = (c and 100.0 * float(items["get_hits"]) / c) or 0.0
        print(
            f"Cache: {h:.2f}% hit rate, {c / 1e6:.2f}M gets, "
            f"{float(items['bytes_read']) / pow(1024, 3):.2f}G read, "
            f"{float(items['uptime']) / 86400.0:.2f} days"
        )


def debian():
    sudo("apt-get -dqq update")
    sudo(
        "apt-get --no-install-recommends -yq install build-essential "
        "ntpdate python2.7 python2.7-dev python-setuptools "
        "python-virtualenv gettext libgmp3-dev "
        "nginx-full uwsgi uwsgi-plugin-python "
        "libmemcached-dev memcached mailutils socat"
    )
    sudo("/etc/init.d/uwsgi start")
    sudo("/etc/init.d/nginx start")
    sudo("/etc/init.d/memcached start")
    sudo("apt-get -q clean")
    sudo("ntpdate pool.ntp.org")


def os_upgrade():
    sudo("apt-get -dqq update")
    sudo("apt-get -yq upgrade")
    sudo("apt-get -q clean; apt-get -q autoclean; apt-get -q autoremove")


# region: internal details
#
# Allow members of group sudo to execute any command without password
# %sudo   ALL=(ALL:ALL) NOPASSWD: ALL


def get_name():
    revision = local("hg head --template '{rev}'", capture=True)
    assert int(revision) >= 0
    name = local("env/bin/python setup.py --fullname", capture=True)
    return name + "." + revision


CURRENT_PATH = LIB_PATH + "/current"


env.colorize_errors = True
env.key_filename = "~/.ssh/id_rsa"
env.ssh_config_path = "~/.ssh/config"
env.use_ssh_config = True
