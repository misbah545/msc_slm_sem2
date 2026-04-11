import re

with open("lib/screens/ai_chat_screen.dart", "r") as f:
    content = f.read()

# Update quick replies list
old_replies = """  final List<String> _quickReplies = [
    "Hii 👋",
    "My Recent Orders 📦",
    "Pending Pickups 🚚",
    "Pending Deliveries 🏁",
    "Pricing & Services 💰",
    "Help & Support ℹ️"
  ];"""

new_replies = """  final List<String> _quickReplies = [
    "Hii 👋",
    "Track My Laundry 📍",
    "My Recent Orders 📦",
    "Pricing & Services 💰",
    "Help & Support ℹ️"
  ];"""

content = content.replace(old_replies, new_replies)

# Update the logic block
old_logic = """      } else if (text == "My Recent Orders 📦" || text == "Pending Pickups 🚚" || text == "Pending Deliveries 🏁") {
        String filterStatus = "";
        if (text.contains("Pickups")) filterStatus = "PENDING,PICKED_UP";
        if (text.contains("Deliveries")) filterStatus = "READY_FOR_DELIVERY,OUT_FOR_DELIVERY";

        try {
          final res = await api.fetchCustomerOrders();
          final orders = res['results'] as List<dynamic>? ?? [];
          
          final filteredOrders = orders.where((o) {
            if (filterStatus.isEmpty) return true;
            return filterStatus.contains(o['status'].toString());
          }).take(3).toList();

          if (filteredOrders.isEmpty) {
            reply = "You don't have any orders matching this request.";
          } else {
            reply = "Here are your orders:\n\n";
            for (var order in filteredOrders) {
               reply += "🔹 Order #${order['id']} - \u20B9${order['total_amount'] ?? '0'}\nStatus: ${order['status']}\nItems: ${order['items']?.length ?? 0}\n\n";
            }
          }
        } catch (e) {
             reply = "Could not fetch orders securely. Please try again.";
        }
      } else if (text == "Pricing & Services 💰") {"""

new_logic = """      } else if (text == "Track My Laundry 📍") {
        try {
          final res = await api.fetchCustomerOrders();
          final orders = res['results'] as List<dynamic>? ?? [];
          
          // Find the most recent active order
          final activeOrder = orders.firstWhere(
            (o) => o['status'] != 'DELIVERED' && o['status'] != 'CANCELLED' && o['status'] != 'COMPLETED', 
            orElse: () => null
          );

          if (activeOrder == null) {
            reply = "Aapka koi bhi ongoing (active) order nahi hai abhi. \nKya aap naya pickup schedule karna chahte hain? 👕";
          } else {
            String status = activeOrder['status'].toString().toUpperCase();
            String msg = "";
            
            if (status == 'PENDING') msg = "wait kar raha hai pickup ka ⏳";
            else if (status == 'PICKED_UP') msg = "pick ho chuka hai aur laundry facility ja raha hai 🚚";
            else if (status == 'IN_PROGRESS' || status == 'WASHING') msg = "abhi wash/dry-clean ho raha hai 🫧";
            else if (status == 'IRONING') msg = "abhi iron (press) ho raha hai ♨️";
            else if (status == 'READY_FOR_DELIVERY') msg = "dhul kar ready hai aur jaldi hi delivery ke liye niklega 📦";
            else if (status == 'OUT_FOR_DELIVERY') msg = "delivery ke liye nikal chuka hai, jaldi hi aap tak pahunchega! 🛵";
            else msg = "'$status' stage me hai";
            
            reply = "📍 **Tracking Status**\n\nAapka Order #${activeOrder['id']} $msg.\n\nTotal Items: ${activeOrder['items']?.length ?? 0}\nAmount: \u20B9${activeOrder['total_amount'] ?? 0}";
          }
        } catch (e) {
          reply = "Tracking details nikalne me problem aayi. Please dobara try karein.";
        }
      } else if (text == "My Recent Orders 📦") {
        try {
          final res = await api.fetchCustomerOrders();
          final orders = res['results'] as List<dynamic>? ?? [];
          final recentOrders = orders.take(3).toList();

          if (recentOrders.isEmpty) {
            reply = "Aapne abhi tak koi order nahi kiya hai.";
          } else {
            reply = "Here are your recent orders:\n\n";
            for (var order in recentOrders) {
               reply += "🔹 Order #${order['id']} - \u20B9${order['total_amount'] ?? '0'}\nStatus: ${order['status']}\nItems: ${order['items']?.length ?? 0}\n\n";
            }
          }
        } catch (e) {
             reply = "Could not fetch orders securely. Please try again.";
        }
      } else if (text == "Pricing & Services 💰") {"""

content = content.replace(old_logic, new_logic)

with open("lib/screens/ai_chat_screen.dart", "w") as f:
    f.write(content)
print("PATCHED ai_chat_screen.dart with tracking")
