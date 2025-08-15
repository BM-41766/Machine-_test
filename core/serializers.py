from rest_framework import serializers
from .models import Organization, User, Project, Task

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['id', 'name', 'created_at']

class UserSerializer(serializers.ModelSerializer):
    organization = OrganizationSerializer(read_only=True)
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'organization']

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    organization_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'organization_id']

    def create(self, validated_data):
        org_id = validated_data.pop('organization_id', None)
        password = validated_data.pop('password')
        user = User(**validated_data)
        if org_id:
            try:
                from .models import Organization
                user.organization = Organization.objects.get(id=org_id)
            except Organization.DoesNotExist:
                raise serializers.ValidationError({'organization_id': 'Organization not found'})
        user.set_password(password)
        user.save()
        return user

class ProjectSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    organization = OrganizationSerializer(read_only=True)

    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'organization', 'created_by', 'created_at']

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['organization'] = user.organization
        validated_data['created_by'] = user
        return super().create(validated_data)

class TaskSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    updated_by = UserSerializer(read_only=True)
    organization = OrganizationSerializer(read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'due_date', 'assigned_to',
            'project', 'organization', 'created_by', 'updated_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['organization', 'created_by', 'updated_by', 'created_at', 'updated_at']

    def validate_assigned_to(self, value):
        request_user = self.context['request'].user
        if value and value.organization != request_user.organization:
            raise serializers.ValidationError("Assigned user must be in the same organization.")
        return value

    def validate_project(self, project):
        # project must belong to same organization
        request_user = self.context['request'].user
        if project.organization != request_user.organization:
            raise serializers.ValidationError("Project must belong to your organization.")
        return project

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['organization'] = user.organization
        validated_data['created_by'] = user
        instance = super().create(validated_data)
        instance._actor = user  # used by signals to log who did the change
        instance.save()
        return instance

    def update(self, instance, validated_data):
        user = self.context['request'].user
        # Ensure assigned_to (if provided) belongs to same org
        assigned = validated_data.get('assigned_to', None)
        if assigned and assigned.organization != user.organization:
            raise serializers.ValidationError("Assigned user must be in the same organization.")
        instance.updated_by = user
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance._actor = user
        instance.save()
        return instance
