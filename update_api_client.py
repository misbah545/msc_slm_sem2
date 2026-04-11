import re

file_path = "lib/core/api_client.dart"
with open(file_path, "r") as f:
    content = f.read()

methods_to_add = """
  Future<Map<String, dynamic>> updateCustomerProfile(Map<String, dynamic> data) async {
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

  Map<String, dynamic> _decode(http.Response res) {
"""

content = content.replace("  Map<String, dynamic> _decode(http.Response res) {", methods_to_add)

with open(file_path, "w") as f:
    f.write(content)
