import re
with open("django_backend/accounts/views.py", "r") as f:
    content = f.read()

old_str = """    if request.method == 'PUT':
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            updated_serializer = self.get_serializer(profile)
            return Response({
                'message': 'Profile updated successfully!',
                'user': {
                    'username': request.user.username,
                    'email': request.user.email,
                    'phone': request.user.phone,
                },
                'profile': updated_serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)"""

new_str = """    if request.method == 'PUT':
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            
            # Update user info if provided
            user_updated = False
            if 'phone' in request.data:
                profile.user.phone = request.data['phone']
                user_updated = True
            if 'password' in request.data and request.data['password']:
                profile.user.set_password(request.data['password'])
                user_updated = True
                
            if user_updated:
                profile.user.save()
                
            updated_serializer = self.get_serializer(profile)
            return Response({
                'message': 'Profile updated successfully!',
                'user': {
                    'username': request.user.username,
                    'email': request.user.email,
                    'phone': profile.user.phone,
                },
                'profile': updated_serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)"""

if old_str in content:
    with open("django_backend/accounts/views.py", "w") as f:
        f.write(content.replace(old_str, new_str))
    print("PATCHED views.py")
else:
    print("NOT FOUND in views.py")
