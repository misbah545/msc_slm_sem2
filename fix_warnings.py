import os
import glob
import re

lib_dir = "lib/screens/"
files = glob.glob(lib_dir + "*.dart")

for filepath in files:
    with open(filepath, "r") as f:
        content = f.read()

    content = re.sub(r'\.withOpacity\(([^)]+)\)', r'.withValues(alpha: \1)', content)

    if "customer_dashboard_screen.dart" in filepath:
        content = content.replace("..scale(", "..scaleByDouble(")

    if "forgot_password_screen.dart" in filepath:
        content = re.sub(r'String _successMessage\s*=\s*.*?;', '', content)

    with open(filepath, "w") as f:
        f.write(content)
