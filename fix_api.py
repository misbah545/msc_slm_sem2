import re
with open("lib/core/api_client.dart", "r") as f:
    text = f.read()

dup = "  Future<Map<String, dynamic>> updateCustomerProfile"
if text.count(dup) > 1:
    parts = text.split("  Map<String, dynamic> _decode")
    first_part = parts[0]
    idx = first_part.find(dup)
    clean_first = first_part[:idx]
    
    clean_code = clean_first + """  Future<Map<String, dynamic>> updateCustomerProfile(Map<String, dynamic> data) async {
    final url = Uri.parse('$baseUrl/api/accounts/api/customers/me/');
    final res = await http.put(
      url,
      headers: _headers,
      body: jsonEncode(data),
    );
    return _decode(res);
  }

  Future<Map<String, dynamic>> sendAiChatMessage(String query) async {
    final url = Uri.parse('$baseUrl/api/chatbot/api/chat/send_message/');
    final res = await http.post(
      url,
      headers: _headers,
      body: jsonEncode({'query': query}),
    );
    return _decode(res);
  }

  Map<String, dynamic> _decode""" + parts[1]
    
    with open("lib/core/api_client.dart", "w") as f:
        f.write(clean_code)
