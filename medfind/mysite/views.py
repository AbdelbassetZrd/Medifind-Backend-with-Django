from django.shortcuts import render
from rest_framework.views import APIView
from django.db.models import Q
from rest_framework import generics, status ,  permissions
from rest_framework.response import Response
from .models import prescriptionSchema , Medicines , CustomUser , Stockpharmacy
from .serializers import PrescriptionSerializer, Medicinesserializer , RegisterSerializer, LoginSerializer, UserSerializer , stockpharmacyserializer , mystockserializer
from rest_framework.permissions import AllowAny
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta 
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import MultiPartParser, FormParser



class PrescriptionListCreate(generics.ListCreateAPIView):
    serializer_class = PrescriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
     if self.request.user.role != 'pharmacy' :
        # Si le user est un docteur → ses prescriptions
        if self.request.user.role == 'doctor':
            return prescriptionSchema.objects.filter(doctor=self.request.user)
        # Si c’est un utilisateur normal → ses prescriptions reçues
        elif self.request.user.role == 'user':
            return prescriptionSchema.objects.filter(user=self.request.user)
        return prescriptionSchema.objects.none()

    def perform_create(self, serializer):
        # Si le docteur est connecté → il crée la prescription
        if self.request.user.role == 'doctor':
            serializer.save(doctor=self.request.user)
        else:
            raise PermissionDenied("Only doctors can create prescriptions.")

class MedicinesListCreate(generics.ListCreateAPIView):
    queryset = Medicines.objects.all()
    serializer_class = Medicinesserializer

    def delete(self, request, *args, **kwargs):
        Medicines.objects.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    

class SearchBrandInFamilyView(APIView):
    
    def get(self, request):
        generic_name = request.query_params.get('genericName', '').strip()
        brand_name = request.query_params.get('brandName', '').strip()

       
        filter_query = Q()

        if generic_name and not brand_name:
                filter_query = Q(genericName__istartswith=generic_name)

        if brand_name and not generic_name:
                filter_query = Q(brandName__istartswith=brand_name)

        if not generic_name and not brand_name:
                medicines = Medicines.objects.all()
             
        if generic_name and brand_name:
                filter_query = Q(genericName__istartswith=generic_name) & Q(brandName__istartswith=brand_name)  
            
        medicines = Medicines.objects.filter(filter_query)

        # Si aucun résultat trouvé
        if not medicines.exists():
            return Response(
                {},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = Medicinesserializer(medicines, many=True)
        return Response(
            {
                "status": "success",
                "results": len(serializer.data),
                "data": {"medicine": serializer.data}
            },
            status=status.HTTP_200_OK
        )
    



class RegisterView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save(is_active=False)
            user.generate_otp()

            # Envoi du mail OTP
            send_mail(
                subject="Votre code de vérification (OTP)",
                message=f"Bonjour {user.first_name},\n\nVotre code OTP est : {user.otp}\nIl expirera dans 5 minutes.",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
                fail_silently=False,
            )

            return Response(
                {"message": "Utilisateur créé. Vérifiez votre email pour le code OTP."},
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
        
            token, _ = Token.objects.get_or_create(user=user)

            return Response({
                "token": token.key,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "photo": user.photo.url if user.photo else None,
                    "role": user.role,
                }
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            request.user.auth_token.delete()
            return Response({"message": "Déconnexion réussie"}, status=status.HTTP_200_OK)
        except Token.DoesNotExist:
            return Response({"error": "Aucun token trouvé"}, status=status.HTTP_400_BAD_REQUEST)



class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        otp = request.data.get('otp')

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response({"error": "Utilisateur introuvable"}, status=404)

        if user.otp != otp:
            return Response({"error": "Code OTP incorrect"}, status=400)

        # Vérifier expiration (5 min)
        if timezone.now() - user.otp_created_at > timedelta(minutes=5):
            return Response({"error": "Code OTP expiré"}, status=400)

        # Activer le compte
        user.is_active = True
        user.otp = None
        user.save()

        return Response({"message": "Compte vérifié avec succès"}, status=200)
    

class MyPrescriptionsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        prescriptions = prescriptionSchema.objects.filter(user=request.user ).select_related('doctor')
        
        
        serializer = PrescriptionSerializer(prescriptions, many=True)
        return Response({
            "status": "success",
            "results": len(serializer.data),
            "data": {
                "prescriptions": serializer.data
            }
        }, status=status.HTTP_200_OK)

class MyusersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role != 'doctor':
            return Response({"error": "Access denied"}, status=status.HTTP_403_FORBIDDEN)
        
        id1 = request.query_params.get('id', '').strip()
        usserqueryfilter = Q(id__istartswith=id1)
        users = CustomUser.objects.filter(usserqueryfilter , role='user')

        # Si aucun résultat trouvé
        if not users.exists():
            return Response(
                {},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = UserSerializer(users, many=True)
        return Response({
            "status": "success",
            "results": len(serializer.data),
            "data": {
                "users": serializer.data
            }
        }, status=status.HTTP_200_OK)
    
class RegenerateOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")

        if not email:
            return Response({"error": "Email requis"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response({"error": "Utilisateur introuvable"}, status=status.HTTP_404_NOT_FOUND)

        if user.is_active:
            return Response({"message": "Ce compte est déjà activé."}, status=status.HTTP_400_BAD_REQUEST)

        # Générer et enregistrer un nouvel OTP
        user.generate_otp()

        # Envoyer l'email OTP
        send_mail(
            subject="Nouveau code de vérification (OTP)",
            message=f"Bonjour {user.first_name},\n\nVotre nouveau code OTP est : {user.otp}\nIl expirera dans 5 minutes.",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return Response(
            {"message": "Un nouveau code OTP a été envoyé à votre adresse email."},
            status=status.HTTP_200_OK
        )
    
class PharmacyStockView(generics.ListCreateAPIView):
    serializer_class = stockpharmacyserializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Stockpharmacy.objects.filter(pharmacy=self.request.user)
    
    def perform_create(self, serializer):
        if self.request.user.role != 'pharmacy':
            return Response({"error": "Only pharmacies can manage stock"}, status=403)
        serializer.save(pharmacy=self.request.user)
   
    def delete(self, request, *args, **kwargs):
        medicine_name = request.query_params.get('medicine')
        if not medicine_name:
         return Response({"error": "Please provide a medicine name."},
                        status=status.HTTP_400_BAD_REQUEST)

    # Chercher le médicament correspondant au nom (insensible à la casse)
        medicine = Medicines.objects.filter(brandName__iexact=medicine_name).first()
        if not medicine:
         return Response({"error": "Medicine not found."},
                        status=status.HTTP_404_NOT_FOUND)

    # Supprimer l’entrée du stock liée à cette pharmacie et ce médicament
        try:
          stock_item = Stockpharmacy.objects.get(pharmacy=request.user, medicine=medicine)
        except Stockpharmacy.DoesNotExist:
          return Response({"error": "This medicine is not in your stock."},
                        status=status.HTTP_404_NOT_FOUND)

        stock_item.delete()
        return Response({"message": f"'{medicine_name}' removed from your stock successfully."},
                    status=status.HTTP_204_NO_CONTENT)

class Mystock(generics.ListAPIView):
    serializer_class = mystockserializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Stockpharmacy.objects.filter(pharmacy=self.request.user)