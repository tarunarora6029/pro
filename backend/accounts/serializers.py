from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from projects.models import Project

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'is_admin', 'password', 'first_name', 'last_name', 'date_joined')
        read_only_fields = ('date_joined',)
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, data):
        username = data.get('username')
        password = data.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if user:
                if user.is_active:
                    data['user'] = user
                else:
                    raise serializers.ValidationError('User account is disabled.')
            else:
                raise serializers.ValidationError('Unable to log in with provided credentials.')
        else:
            raise serializers.ValidationError('Must include username and password.')
        
        return data

class ProjectSerializer(serializers.ModelSerializer):
    assigned_users = UserSerializer(many=True, read_only=True)
    assigned_user_ids = serializers.ListField(
        child=serializers.IntegerField(), 
        write_only=True, 
        required=False
    )
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Project
        fields = ('id', 'name', 'description', 'created_by', 'assigned_users', 
                 'assigned_user_ids', 'created_at', 'updated_at')
    
    def create(self, validated_data):
        assigned_user_ids = validated_data.pop('assigned_user_ids', [])
        project = Project.objects.create(**validated_data)
        if assigned_user_ids:
            project.assigned_users.set(assigned_user_ids)
        return project
    
    def update(self, instance, validated_data):
        assigned_user_ids = validated_data.pop('assigned_user_ids', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if assigned_user_ids is not None:
            instance.assigned_users.set(assigned_user_ids)
        
        return instance
