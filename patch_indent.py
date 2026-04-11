with open("django_backend/accounts/views.py", "r") as f:
    lines = f.readlines()

new_lines = []
in_customer_profile_views = False
for line in lines:
    if line.startswith("@action(detail=False, methods=['get', 'put']"):
        in_customer_profile_views = True
    elif line.startswith("# -------------------------"):
        in_customer_profile_views = False
        
    if in_customer_profile_views and not line.isspace() and len(line) > 1:
        if not line.startswith("    "):
            new_lines.append("    " + line)
        else:
            new_lines.append(line)
    else:
        new_lines.append(line)

with open("django_backend/accounts/views.py", "w") as f:
    f.writelines(new_lines)
print("Indentation fixed.")
