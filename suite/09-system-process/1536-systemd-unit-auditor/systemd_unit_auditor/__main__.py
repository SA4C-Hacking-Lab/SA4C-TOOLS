import argparse, configparser, pathlib
FOOTER = 'Examples:\npython -m systemd_unit_auditor my-service.service\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
RISK={'Service':{'User':'Service has no explicit User; confirm privilege requirements','NoNewPrivileges':'Consider NoNewPrivileges=true','ProtectSystem':'Consider ProtectSystem=strict or full','PrivateTmp':'Consider PrivateTmp=true','ProtectHome':'Consider ProtectHome=true'}}
def audit(path):
    cp=configparser.ConfigParser(interpolation=None,strict=False); cp.optionxform=str; cp.read(path,encoding='utf-8'); out=[]
    if not cp.sections(): out.append('No valid INI sections found')
    if 'Service' not in cp: out.append('Missing [Service] section')
    for key,msg in RISK['Service'].items():
        if 'Service' in cp and key not in cp['Service']: out.append(msg)
    if 'Service' in cp:
        for key in ('ExecStart','ExecStartPre','ExecStartPost'):
            if key in cp['Service'] and cp['Service'][key].strip().startswith(('/tmp/','/var/tmp/')): out.append(f'{key} executes from a temporary directory; review trust and permissions')
        if cp['Service'].get('User','').lower()=='root': out.append('Service explicitly runs as root; verify necessity')
    return out
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Static hardening review of a systemd unit file.'); p.add_argument('file'); p.add_argument('--version',action='version',version='systemd-unit-auditor 0.1.0'); a=p.parse_args(); findings=audit(a.file); print(f'Systemd unit audit: {a.file}')
    for x in findings: print('[REVIEW] '+x)
    if not findings: print('No basic hardening concerns detected; this is not a complete security assessment.')
    return 1 if findings else 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
