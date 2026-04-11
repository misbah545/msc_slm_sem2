import re
with open("lib/screens/profile_settings_screen.dart", "r") as f:
    content = f.read()

content = "import 'package:flutter/foundation.dart';\n" + content

old_img = """                              child: _selectedImage != null
                                  // For web/mobile compatibility with image_picker XFile
                                  ? Image.network(_selectedImage!.path, fit: BoxFit.cover, errorBuilder: (c, e, s) => Image.file(File(_selectedImage!.path), fit: BoxFit.cover))
                                  : (_profileImageUrl != null
                                      ? Image.network(_profileImageUrl!, fit: BoxFit.cover)
                                      : const Icon(Icons.person, size: 60, color: Color(0xFF94A3B8))),"""

new_img = """                              child: _selectedImage != null
                                  ? (kIsWeb 
                                      ? Image.network(_selectedImage!.path, fit: BoxFit.cover) 
                                      : Image.file(File(_selectedImage!.path), fit: BoxFit.cover))
                                  : (_profileImageUrl != null
                                      ? Image.network(_profileImageUrl!, fit: BoxFit.cover)
                                      : const Icon(Icons.person, size: 60, color: Color(0xFF94A3B8))),"""

content = content.replace(old_img, new_img)

with open("lib/screens/profile_settings_screen.dart", "w") as f:
    f.write(content)
print("PATCHED image render")
