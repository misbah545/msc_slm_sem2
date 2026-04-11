import os, re
def repl(f, p, r):
    try:
        with open(f, 'r') as file: c = file.read()
        with open(f, 'w') as file: file.write(re.sub(p, r, c))
        print(f"Patched {f}")
    except Exception as e:
        print(f"Error {f}: {e}")

repl('lib/screens/ai_chat_screen.dart', r'_ChatScreenState', 'ChatScreenState')
repl('lib/screens/profile_settings_screen.dart', r'_ProfileSettingsScreenState', 'ProfileSettingsScreenState')
repl('lib/screens/forgot_password_screen.dart', r'String _error = .*?;', '')
repl('lib/screens/order_details_screen.dart', r'final updatedOrder = await ', 'await ')
repl('lib/screens/profile_settings_screen.dart', r'String\? _profileImageUrl;', '')
repl('lib/screens/profile_settings_screen.dart', r'Future<void> _pickImage[\s\S]*?\}', '')
repl('lib/screens/driver_dashboard_screen.dart', r'Map<String, dynamic>\? _driverProfile;', '')
