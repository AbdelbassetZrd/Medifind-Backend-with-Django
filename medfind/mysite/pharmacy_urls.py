from django.urls import path
from .views import RegisterView, LoginView, LogoutView , VerifyOTPView , PharmacyStockView , RegenerateOTPView , Mystock

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('regenerate-otp/', RegenerateOTPView.as_view(), name='regenerate-otp'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('updatestock/', PharmacyStockView.as_view(), name='stock'),
    path('mystock/', Mystock.as_view(), name='mystock'),
]