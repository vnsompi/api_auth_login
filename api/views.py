import json
from api import models
from .serializers import UserSerializer
from  django.contrib.auth.models import User
from rest_framework import generics
from django.shortcuts import redirect
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework.response import Response
from allauth.socialaccount.models import SocialAccount,SocialToken
from rest_framework_simplejwt.tokens import RefreshToken, Token
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required  # ✅ correct

# Create your views here.


User = get_user_model()

class UserCreate(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


class UserDetailView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
       return self.request.user
    

@login_required
def google_login_callback(request):
    user = request.user

    social_accounts = SocialAccount.objects.filter(user=user)
    # cette fonction veut dire que l'utilisateur est connecté avec Google
    print("Social Account for user : ", social_accounts)


    social_account = social_accounts.first()


    if not social_accounts:
        print("No social accounts found for user.", user)
        # cette condition veut dire que si le compte social existe il va  rediriger vers la page d'accueil
        return redirect('http://localhost:5173/login/callback/?error=No_social_account')

    token = SocialToken.objects.filter(account=social_account, account_provider='google').first()
    # il veut dire que si le token existe il va  rediriger vers la page d'accueil
    if token:
        print('Google token found for user:', token.token)
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        return redirect(f'http://localhost:5173/login/callback/?access_token={access_token}')
    else:
        print("No Google token found for user.", user)
        return redirect('http://localhost:5173/login/callback/?error=No_google_token')
    


@csrf_exempt
def validate_google_token(request):
    if request.method == 'POST':
        token = request.POST.get('token')
        try:
            data = json.loads(request.body)
            google_access_token = data.get('access_token')
            print(google_access_token)

            if not google_access_token:
                return JsonResponse({'detail': 'Access Token is missing.'}, status=400)
            return JsonResponse({'valid': 'true'})
        
        except json.JSONDecodeError:
            return JsonResponse({'detail': 'Invalid JSON.'}, status=400)

    return JsonResponse({'detail': 'Method not allowed'}, status=405)