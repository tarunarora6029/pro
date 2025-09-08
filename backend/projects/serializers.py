class ProjectSerializer(serializers.ModelSerializer):
    assigned_users = UserSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = Project
        fields = (
            "id",
            "name",
            "description",
            "created_by",
            "assigned_users",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "assigned_users", "created_at", "updated_at")

    def create(self, validated_data):
        request = self.context.get("request")
        user = request.user

        # prevent admins from creating projects
        if user.is_admin:
            raise serializers.ValidationError("Admins cannot create projects.")

        # create project with logged-in user as creator
        project = Project.objects.create(created_by=user, **validated_data)

        # auto-assign the creator as a member
        project.assigned_users.add(user)

        return project

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
