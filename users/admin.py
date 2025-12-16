from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Perfil'
    fk_name = 'user'


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ['username', 'email', 'first_name', 'last_name', 'get_rol', 'is_active']
    list_filter = ['is_active', 'profile__rol']

    def get_rol(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.get_rol_display()
        return '-'
    get_rol.short_description = 'Rol'


# Re-registrar UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'rol', 'telefono', 'activo', 'fecha_ingreso']
    list_filter = ['rol', 'activo']
    search_fields = ['user__username', 'user__email', 'telefono']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
