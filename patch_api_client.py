import re
with open("lib/core/api_client.dart", "r") as f:
    content = f.read()

old_get = """  Future<Map<String, dynamic>> fetchCustomerProfile() async {
    final url = Uri.parse('$baseUrl/api/customer/profile/');
    final res = await http.get(url, headers: _headers);
    return _decode(res);
  }"""

new_get = """  Future<Map<String, dynamic>> fetchCustomerProfile() async {
    final url = Uri.parse('$baseUrl/api/accounts/api/customers/customer_profile/');
    final res = await http.get(url, headers: _headers);
    return _decode(res);
  }"""

old_put = """  Future<Map<String, dynamic>> updateCustomerProfile(Map<String, dynamic> data) async {
    final url = Uri.parse('$baseUrl/api/accounts/api/customers/me/');
    final res = await http.put(
      url,
      headers: _headers,
      body: jsonEncode(data),
    );
    return _decode(res);
  }"""

new_put = """  Future<Map<String, dynamic>> updateCustomerProfile(Map<String, dynamic> data) async {
    final url = Uri.parse('$baseUrl/api/accounts/api/customers/customer_profile/');
    final res = await http.put(
      url,
      headers: _headers,
      body: jsonEncode(data),
    );
    return _decode(res);
  }

  Future<Map<String, dynamic>> uploadProfileImage(String filePath) async {
    final url = Uri.parse('$baseUrl/api/accounts/api/customers/upload_profile_image/');
    
    var request = http.MultipartRequest('POST', url)
      ..headers.addAll({
        'Authorization': 'Bearer $token',
      })
      ..files.add(await http.MultipartFile.fromPath('image', filePath));

    var streamedResponse = await request.send();
    var response = await http.Response.fromStream(streamedResponse);
    return _decode(response);
  }"""

content = content.replace(old_get, new_get).replace(old_put, new_put)

with open("lib/core/api_client.dart", "w") as f:
    f.write(content)
print("PATCHED api_client.dart")
