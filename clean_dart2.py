import os, re
def repl(f, p, r):
    with open(f, 'r') as file: c = file.read()
    with open(f, 'w') as file: file.write(re.sub(p, r, c))
    print(f"Patched {f}")

# driver_dashboard_screen.dart methods
c = open('lib/screens/driver_dashboard_screen.dart', 'r').read()
c = re.sub(r'Widget _buildStatItem.*?return.*?\}\n\s*\}', '', c, flags=re.DOTALL)
c = re.sub(r'Widget _statDivider.*?return.*?\}', '', c, flags=re.DOTALL)
c = re.sub(r'Widget _infoRow.*?return.*?\}', '', c, flags=re.DOTALL)
c = re.sub(r'Widget _infoChip.*?return.*?\}', '', c, flags=re.DOTALL)
open('lib/screens/driver_dashboard_screen.dart', 'w').write(c)

# test_parse.dart print
repl('test_parse.dart', r'print\(', '// print(')
