import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../core/api_client.dart';
import '../core/app_state.dart';
import '../main.dart';
import 'register_screen.dart';
import 'forgot_password_screen.dart';

class LoginScreen extends StatefulWidget {
  final String? initialRole;
  const LoginScreen({super.key, this.initialRole});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _username = TextEditingController();
  final _password = TextEditingController();
  
  bool _isPasswordObscured = true;
  bool _loading = false;
  String? _error;
  
  late String _currentRole;
  int _selectedRole = 0; // 0: Customer, 1: Driver

  @override
  void initState() {
    super.initState();
    _currentRole = widget.initialRole ?? 'CUSTOMER';
    _selectedRole = _currentRole == 'DRIVER' ? 1 : 0;
  }

  @override
  void dispose() {
    _username.dispose();
    _password.dispose();
    super.dispose();
  }

  void _showErrorAlert(String title, String message, {Color color = Colors.red}) {
    if (!mounted) return;
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: Row(
          children: [
            Icon(Icons.error_outline, color: color, size: 28),
            const SizedBox(width: 8),
            Expanded(child: Text(title, style: TextStyle(color: color, fontWeight: FontWeight.bold))),
          ],
        ),
        content: Text(message, style: const TextStyle(fontSize: 15)),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('OK', style: TextStyle(color: Color(0xFF0F766E), fontWeight: FontWeight.bold, fontSize: 16)),
          ),
        ],
      ),
    );
  }

  Future<void> _login() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _loading = true;
      _error = null;
    });

    final appState = context.read<AppState>();
    final api = ApiClient(baseUrl: appState.baseUrl);

    final response = await api.login(_username.text.trim(), _password.text.trim());
    
    if (response['access'] != null) {
      final userType = response['user_type'] as String?;
      final username = response['username'] as String?;
      final userId = response['user_id'] as int?;
      
      // Enforce Role Restriction: Registered Driver must login as Driver, Customer as Customer
      if (userType != _currentRole) {
        setState(() => _loading = false);
        _showErrorAlert(
          'Role Mismatch', 
          'This account is registered as a $userType. Please switch the role to $userType at the top to continue.',
          color: Colors.orange
        );
        return;
      }
      
      // Save session with full user data
      await appState.setSession(
        response['access'] as String,
        response['refresh'] as String? ?? '', // Capture refresh token
        userType ?? 'UNKNOWN',
        username ?? 'Unknown',
        userId ?? 0,
      );

      if (mounted) {
        Navigator.of(context).pushAndRemoveUntil(
          MaterialPageRoute(builder: (context) => const AppEntry()),
          (route) => false,
        );
      }
    } else {
      setState(() {
        _loading = false;
      });

      String errorMsg = 'Login failed. Please check credentials.';
      final errorData = response['error'];
      if (errorData is Map) {
        if (errorData.containsKey('detail')) {
          errorMsg = errorData['detail'].toString();
        } else if (errorData.isNotEmpty) {
          errorMsg = errorData.values.first.toString();
        }
      } else if (errorData != null) {
        errorMsg = errorData.toString();
      }

      if (errorMsg.toLowerCase().contains('incorrect password')) {
        if (mounted) {
          showDialog(
            context: context,
            builder: (ctx) => AlertDialog(
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              title: const Row(
                children: [
                   Icon(Icons.lock_outline, color: Colors.orange, size: 28),
                   SizedBox(width: 8),
                   Text('Incorrect Password', style: TextStyle(color: Colors.orange, fontWeight: FontWeight.bold)),
                ],
              ),
              content: const Text('The password you entered is incorrect. Would you like to reset your password?'),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(ctx),
                  child: const Text('Try Again', style: TextStyle(color: Colors.grey)),
                ),
                ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF0F766E),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                  ),
                  onPressed: () {
                    Navigator.pop(ctx);
                    Navigator.push(
                      context,
                      MaterialPageRoute(builder: (context) => const ForgotPasswordScreen()),
                    );
                  },
                  child: const Text('Forgot Password', style: TextStyle(color: Colors.white)),
                ),
              ],
            ),
          );
        }
      } else if (errorMsg.toLowerCase().contains('no active account found') || errorMsg.toLowerCase().contains('not found')) {
        if (mounted) {
          showDialog(
            context: context,
            builder: (ctx) => AlertDialog(
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              title: const Row(
                children: [
                  Icon(Icons.error_outline, color: Colors.red, size: 28),
                  SizedBox(width: 8),
                  Text('Account Not Found', style: TextStyle(color: Colors.red, fontWeight: FontWeight.bold)),
                ],
              ),
              content: const Text('We could not find an active account with these credentials. Would you like to create a new one?'),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(ctx),
                  child: const Text('Try Again', style: TextStyle(color: Colors.grey)),
                ),
                ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF0F766E),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                  ),
                  onPressed: () {
                    Navigator.pop(ctx);
                    Navigator.pushReplacement(
                      context,
                      MaterialPageRoute(builder: (context) => RegisterScreen(initialRole: _currentRole)),
                    );
                  },
                  child: const Text('Register', style: TextStyle(color: Colors.white)),
                ),
              ],
            ),
          );
        }
      } else {
        _showErrorAlert('Login Failed', errorMsg);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      appBar: AppBar(
        title: const Text('Welcome Back', style: TextStyle(color: Colors.black87, fontWeight: FontWeight.w600)),
        backgroundColor: Colors.white,
        foregroundColor: Colors.black,
        elevation: 0,
        centerTitle: true,
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const SizedBox(height: 12),
              const Center(
                child: Text(
                  'Login to Smart Laundry',
                  style: TextStyle(
                    fontSize: 28, 
                    fontWeight: FontWeight.w900, 
                    color: Color(0xFF0F766E),
                    letterSpacing: 0.5,
                  ),
                ),
              ),
              const SizedBox(height: 6),
              const Center(
                child: Text(
                  'Please sign in to continue',
                  style: TextStyle(fontSize: 16, color: Color(0xFF64748B), fontWeight: FontWeight.w500),
                ),
              ),
              const SizedBox(height: 32),
              // Compact Role Switcher
              Container(
                decoration: BoxDecoration(
                  color: Colors.grey.shade100,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: Colors.grey.shade200),
                ),
                padding: const EdgeInsets.all(4),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    _roleBox(0, Icons.shopping_cart_outlined, 'Customer'),
                    _roleBox(1, Icons.local_shipping_outlined, 'Driver'),
                  ],
                ),
              ),
              const SizedBox(height: 40),
              Form(
                key: _formKey,
                child: Column(
                  children: [
                    _inputField(
                      _username, 
                      'Username, Email, or Mobile', 
                      Icons.person_outline,
                      validator: (value) {
                         if (value == null || value.trim().isEmpty) return 'Required';
                         if (value.contains('@') && !RegExp(r'^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$').hasMatch(value.trim())) {
                           return 'Enter a valid email address format';
                         }
                         return null;
                      }
                    ),
                    const SizedBox(height: 16),
                    _passwordField(
                      _password, 
                      'Password', 
                      _isPasswordObscured, 
                      (val) => setState(() => _isPasswordObscured = val)
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 12),
              // Forgot password link
              Align(
                alignment: Alignment.centerRight,
                child: GestureDetector(
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(builder: (context) => const ForgotPasswordScreen()),
                    );
                  },
                  child: const Text('Forgot Password?', style: TextStyle(color: Color(0xFF0F766E), fontWeight: FontWeight.bold, fontSize: 14)),
                ),
              ),
              const SizedBox(height: 24),
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF0F766E),
                    elevation: 4,
                    shadowColor: const Color(0xFF0F766E).withValues(alpha: 0.4),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                  ),
                  onPressed: _loading ? null : _login,
                  child: _loading 
                    ? const SizedBox(height: 24, width: 24, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2.5))
                    : const Text(
                        'LOGIN',
                        style: TextStyle(fontSize: 16, fontWeight: FontWeight.w800, letterSpacing: 1.2, color: Colors.white),
                      ),
                ),
              ),
              const SizedBox(height: 24),
              // Register Redirection
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Text('Don\'t have an account? ', style: TextStyle(color: Colors.black54, fontSize: 15)),
                  GestureDetector(
                    onTap: () => Navigator.pushReplacement(
                      context, 
                      MaterialPageRoute(builder: (context) => RegisterScreen(initialRole: _currentRole))
                    ),
                    child: const Text('Register', style: TextStyle(color: Color(0xFF0F766E), fontWeight: FontWeight.bold, fontSize: 15)),
                  ),
                ],
              ),
              const SizedBox(height: 32),
            ],
          ),
        ),
      ),
    );
  }

  Widget _roleBox(int index, IconData icon, String label) {
    final selected = _selectedRole == index;
    return Expanded(
      child: GestureDetector(
        onTap: () {
          setState(() {
            _selectedRole = index;
            _currentRole = index == 1 ? 'DRIVER' : 'CUSTOMER';
            // Clear error on role switch
            if (_error?.contains('Role Mismatch') == true) _error = null;
          });
        },
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 180),
          padding: const EdgeInsets.symmetric(vertical: 12),
          decoration: BoxDecoration(
            color: selected ? Colors.white : Colors.transparent,
            borderRadius: BorderRadius.circular(8),
            boxShadow: selected ? [
              BoxShadow(color: Colors.black.withValues(alpha: 0.04), blurRadius: 4, offset: const Offset(0, 2))
            ] : [],
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(icon, size: 20, color: selected ? const Color(0xFF0F766E) : Colors.black54),
              const SizedBox(width: 8),
              Text(
                label,
                style: TextStyle(
                  fontSize: 15,
                  fontWeight: selected ? FontWeight.w700 : FontWeight.w500,
                  color: selected ? const Color(0xFF0F766E) : Colors.black54,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _inputField(TextEditingController controller, String hint, IconData icon, {String? Function(String?)? validator}) {
    return TextFormField(
      controller: controller,
      validator: validator ?? (value) => value == null || value.trim().isEmpty ? 'Required' : null,
      decoration: InputDecoration(
        prefixIcon: Icon(icon, color: const Color(0xFF0F766E)),
        hintText: hint,
        hintStyle: const TextStyle(color: Colors.black38),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: BorderSide(color: Colors.grey.shade300, width: 1.5),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: Color(0xFF0F766E), width: 2),
        ),
        errorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: Colors.red, width: 1),
        ),
        focusedErrorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: Colors.red, width: 2),
        ),
        filled: true,
        fillColor: Colors.white,
        contentPadding: const EdgeInsets.symmetric(vertical: 18, horizontal: 16),
      ),
    );
  }

  Widget _passwordField(TextEditingController controller, String hint, bool isObscured, Function(bool) onToggle) {
    return TextFormField(
      controller: controller,
      obscureText: isObscured,
      decoration: InputDecoration(
        prefixIcon: const Icon(Icons.lock_outline, color: Color(0xFF0F766E)),
        suffixIcon: IconButton(
          icon: Icon(
            isObscured ? Icons.visibility_off_outlined : Icons.visibility_outlined,
            color: Colors.grey.shade600,
          ),
          onPressed: () => onToggle(!isObscured),
        ),
        hintText: hint,
        hintStyle: const TextStyle(color: Colors.black38),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: BorderSide(color: Colors.grey.shade300, width: 1.5),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: Color(0xFF0F766E), width: 2),
        ),
        errorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: Colors.red, width: 1),
        ),
        focusedErrorBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(16),
          borderSide: const BorderSide(color: Colors.red, width: 2),
        ),
        filled: true,
        fillColor: Colors.white,
        contentPadding: const EdgeInsets.symmetric(vertical: 18, horizontal: 16),
      ),
      validator: (value) => value == null || value.isEmpty ? 'Required' : null,
    );
  }
}
