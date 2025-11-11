from rest_framework import serializers
from .models import prescriptionSchema , Medicines , Stockpharmacy
from .models import CustomUser
from django.contrib.auth import authenticate


class PrescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = prescriptionSchema
        fields = ["id","doctor", "user", "medicines", "createdAt"]
        read_only_fields = ['doctor']

class Medicinesserializer(serializers.ModelSerializer):
    class Meta : 
        model = Medicines
        fields = '__all__'
        read_only_fields = ['id']



class mystockserializer(serializers.ModelSerializer):
    medicine = serializers.SerializerMethodField()

    class Meta:
        model = Stockpharmacy
        fields = ['id', 'medicine', 'quantity', 'available', 'updated_at']

    def get_medicine(self, obj):
        # Affiche le nom du médicament (brandName ou genericName)
        return {
            "id": obj.medicine.id,
            "brandName": obj.medicine.brandName,
            "genericName": obj.medicine.genericName,
        }




class stockpharmacyserializer(serializers.ModelSerializer):
    medicine = serializers.CharField()  # On accepte un nom, pas un ID

    class Meta:
        model = Stockpharmacy
        fields = ['medicine', 'quantity', 'available']

    def create(self, validated_data):
        pharmacy = self.context['request'].user
        medicine_name = validated_data.pop('medicine')

        #  On cherche le premier médicament dont le nom commence par medicine_name
        medicine_qs = Medicines.objects.filter(brandName__istartswith=medicine_name)

        if medicine_qs.exists():
            medicine = medicine_qs.first()  # Prend le premier trouvé
        else:
            #  Sinon on le crée
            medicine = Medicines.objects.create(
                brandName=medicine_name,
                genericName=medicine_name
            )

        #  Créer ou mettre à jour le stock
        stock, created = Stockpharmacy.objects.update_or_create(
            pharmacy=pharmacy,
            medicine=medicine,
            defaults=validated_data
        )

        return stock

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'first_name', 'last_name', 'photo', 'role', 'latitude', 'longitude']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.role != 'pharmacy':
            data.pop('latitude', None)
            data.pop('longitude', None)
        return data


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = ['email', 'first_name', 'last_name', 'password', 'role', 'latitude', 'longitude', 'photo']

    def validate(self, attrs):
        role = attrs.get('role')

        # Si c’est une pharmacie → latitude & longitude requis
        if role == 'pharmacy':
            if attrs.get('latitude') is None or attrs.get('longitude') is None:
                raise serializers.ValidationError(
                    "Latitude et longitude sont obligatoires pour une pharmacie."
                )

        # Si ce n’est pas une pharmacie → on ignore ces champs
        else:
            attrs['latitude'] = None
            attrs['longitude'] = None

        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = CustomUser.objects.create_user(**validated_data)
        if password:
          user.set_password(password)
          user.save()
        return user

    
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(email=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_active:
            raise serializers.ValidationError("User is deactivated")
        return user
    
