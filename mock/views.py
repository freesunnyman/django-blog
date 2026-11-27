"""Views for mock app."""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import MockUser, MockToken, MockCiCode
import random
import json
import datetime


def validate_token(request):
    """Validate access token from request headers."""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    token = auth_header.split(' ')[1]
    try:
        token_obj = MockToken.objects.get(access_token=token)
        import datetime
        from django.utils import timezone
        if token_obj.access_token_expiry > timezone.now():
            return token_obj.user
    except MockToken.DoesNotExist:
        pass
    return None


@csrf_exempt
def token_obtain(request):
    """Obtain access token using username and password."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            password = data.get('password')
        except:
            return JsonResponse({'code': -1, 'message': 'Invalid JSON data'}, status=400)

        if not username or not password:
            return JsonResponse({'code': -1, 'message': 'Username and password are required'}, status=400)

        try:
            user = MockUser.objects.get(username=username)
            if not user.check_password(password):
                return JsonResponse({'code': -1, 'message': 'Invalid password'}, status=401)
        except MockUser.DoesNotExist:
            # Create new user if not exists
            user = MockUser(username=username)
            user.set_password(password)
            user.save()

        # Generate tokens
        access_token = MockToken.generate_token()
        refresh_token = MockToken.generate_token()
        access_expiry = MockToken.generate_expiry(30)  # 30 minutes
        refresh_expiry = MockToken.generate_expiry(1440)  # 24 hours

        # Save or update token
        MockToken.objects.filter(user=user).delete()
        MockToken.objects.create(
            user=user,
            access_token=access_token,
            refresh_token=refresh_token,
            access_token_expiry=access_expiry,
            refresh_token_expiry=refresh_expiry
        )

        return JsonResponse({
            'code': 0,
            'message': 'Success',
            'data': {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'access_expiry': access_expiry.strftime('%Y-%m-%d %H:%M:%S'),
                'refresh_expiry': refresh_expiry.strftime('%Y-%m-%d %H:%M:%S')
            }
        })

    return JsonResponse({'code': -1, 'message': 'Method not allowed'}, status=405)


@csrf_exempt
def token_refresh(request):
    """Refresh access token using refresh token."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            refresh_token = data.get('refresh_token')
        except:
            return JsonResponse({'code': -1, 'message': 'Invalid JSON data'}, status=400)

        if not refresh_token:
            return JsonResponse({'code': -1, 'message': 'Refresh token is required'}, status=400)

        try:
            token_obj = MockToken.objects.get(refresh_token=refresh_token)
            from django.utils import timezone
            if token_obj.refresh_token_expiry > timezone.now():
                # Generate new access token
                access_token = MockToken.generate_token()
                access_expiry = MockToken.generate_expiry(30)

                token_obj.access_token = access_token
                token_obj.access_token_expiry = access_expiry
                token_obj.save()

                return JsonResponse({
                    'code': 0,
                    'message': 'Success',
                    'data': {
                        'access_token': access_token,
                        'access_expiry': access_expiry.strftime('%Y-%m-%d %H:%M:%S')
                    }
                })
        except MockToken.DoesNotExist:
            pass

        return JsonResponse({'code': -1, 'message': 'Invalid or expired refresh token'}, status=401)

    return JsonResponse({'code': -1, 'message': 'Method not allowed'}, status=405)


@csrf_exempt
def get_ip(request):
    """Get mock IPv4 address."""
    if request.method == 'POST':
        user = validate_token(request)
        if not user:
            return JsonResponse({'code': -1, 'message': 'Invalid or expired token'}, status=401)

        # Generate random IPv4 address
        ip = f"{random.randint(1, 254)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"

        return JsonResponse({
            'code': 0,
            'message': 'Success',
            'data': {'ip': ip}
        })

    return JsonResponse({'code': -1, 'message': 'Method not allowed'}, status=405)


@csrf_exempt
def get_ci_code(request):
    """Get CI code."""
    if request.method == 'POST':
        user = validate_token(request)
        if not user:
            return JsonResponse({'code': -1, 'message': 'Invalid or expired token'}, status=401)

        # Generate CI code
        ci_code = MockCiCode.generate_next_ci_code()
        MockCiCode.objects.create(ci_code=ci_code)

        return JsonResponse({
            'code': 0,
            'message': 'Success',
            'data': {'ci_code': ci_code}
        })

    return JsonResponse({'code': -1, 'message': 'Method not allowed'}, status=405)


@csrf_exempt
def create_ecs(request):
    """Create mock ECS server."""
    if request.method == 'POST':
        user = validate_token(request)
        if not user:
            return JsonResponse({'code': -1, 'message': 'Invalid or expired token'}, status=401)

        try:
            data = json.loads(request.body)
            name = data.get('name')
            password = data.get('password')
            instance_type = data.get('instance_type')
        except:
            return JsonResponse({'code': -1, 'message': 'Invalid JSON data'}, status=400)

        if not name or not password or not instance_type:
            return JsonResponse({'code': -1, 'message': 'Name, password, and instance type are required'}, status=400)

        # Generate mock data
        ip = f"{random.randint(1, 254)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
        status = 'running'
        region = 'cn-hangzhou'
        zone = 'cn-hangzhou-b'
        created_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return JsonResponse({
            'code': 0,
            'message': 'Success',
            'data': {
                'id': f"ecs-{random.randint(100000, 999999)}",
                'name': name,
                'ip': ip,
                'instance_type': instance_type,
                'status': status,
                'region': region,
                'zone': zone,
                'created_at': created_at
            }
        })

    return JsonResponse({'code': -1, 'message': 'Method not allowed'}, status=405)


@csrf_exempt
def ecs_callback(request):
    """ECS callback endpoint."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except:
            return JsonResponse({'code': -1, 'message': 'Invalid JSON data'}, status=400)

        # Log callback data (in a real system, you would save this to the database)
        print("ECS Callback Data:", data)

        return JsonResponse({
            'code': 0,
            'message': 'Callback received successfully'
        })

    return JsonResponse({'code': -1, 'message': 'Method not allowed'}, status=405)