import re

with open("lib/core/api_client.dart", "r") as f:
    content = f.read()

old_getOrders = """  Future<Map<String, dynamic>> getCustomerOrders() async {
    final url = Uri.parse('$baseUrl/api/customer/orders/');
    final res = await http.get(url, headers: _headers);
    return _decode(res);
  }"""

new_getOrders = """  Future<Map<String, dynamic>> fetchCustomerOrders() async {
    final url = Uri.parse('$baseUrl/api/orders/api/orders/');
    final res = await http.get(url, headers: _headers);
    return _decode(res);
  }
  
  Future<Map<String, dynamic>> getCustomerOrders() async {
    return fetchCustomerOrders();
  }"""

if old_getOrders in content:
    content = content.replace(old_getOrders, new_getOrders)
else:
    # If not found exactly, just append it
    content = content.replace("  // ==================== CUSTOMER ENDPOINTS ====================", "  // ==================== CUSTOMER ENDPOINTS ====================\n\n  Future<Map<String, dynamic>> fetchCustomerOrders() async {\n    final url = Uri.parse('$baseUrl/api/orders/api/orders/');\n    final res = await http.get(url, headers: _headers);\n    return _decode(res);\n  }")

content = content.replace("$baseUrl/api/customer/orders/", "$baseUrl/api/orders/api/orders/")

with open("lib/core/api_client.dart", "w") as f:
    f.write(content)
print("PATCHED api_client.dart for orders 404 and fetchCustomerOrders")
