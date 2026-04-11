import os
import re

def repl(file, p, r):
    with open(file, 'r') as f: c = f.read()
    with open(file, 'w') as f: f.write(re.sub(p, r, c))

repl('lib/screens/ai_chat_screen.dart', r'_ChatScreenState', 'ChatScreenState')
repl('lib/screens/profile_settings_screen.dart', r'_ProfileSettingsScreenState', 'ProfileSettingsScreenState')
repl('lib/screens/forgot_password_screen.dart', r'String _error = .*', '')
repl('lib/screens/order_details_screen.dart', r'final updatedOrder = await', 'await')

# Remove unused from profile settings
repl('lib/screens/profile_settings_screen.dart', r'String\? _profileImageUrl;', '')
repl('lib/screens/profile_settings_screen.dart', r'Future<void> _pickImage\(\)[\s\S]*?\}', '')

# Remove unused from driver dashboard
repl('lib/screens/driver_dashboard_screen.dart', r'Map<String, dynamic>\? _driverProfile;', '')

