from django.urls import path
from .views import RegisterView, LoginView, LogoutView , VerifyOTPView , PrescriptionListCreate , MyusersView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path("prescription/", PrescriptionListCreate.as_view(), name="Prescription-view-create"),
    path('myusers/', MyusersView.as_view(), name='my-users'),

]