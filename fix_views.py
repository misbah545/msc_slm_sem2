with open('django_backend/accounts/views.py', 'r') as f:
    lines = f.readlines()

new_lines = []
in_func = False
for line in lines:
    if line.startswith("    @action(detail=False, methods=['get', 'put']"):
        in_func = True
        new_lines.append(line)
        continue
    elif line.startswith("# -------------------------"):
        in_func = False
        new_lines.append(line)
        continue

    if in_func:
        if not line.startswith("        ") and len(line.strip()) > 0 and not line.startswith("    @"):
            new_lines.append("    " + line)
        elif line.startswith("    @action(detail=False, methods=['post']"):
            new_lines.append(line)
        else:
            new_lines.append(line)
    else:
        new_lines.append(line)

with open('django_backend/accounts/views.py', 'w') as f:
    f.writelines(new_lines)
