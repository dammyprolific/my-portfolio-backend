from django.contrib import admin
from django.utils.html import format_html
from .models import Projects, Skill, Experience, Education, ContactMessage


@admin.register(Projects)
class ProjectsAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'tech_stack', 'github_link', 'live_link', 'image_preview')
    search_fields = ('title', 'tech_stack', 'features')
    list_filter = ('tech_stack',)
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Image'


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'level')
    search_fields = ('name', 'languages', 'Frameworks', 'Databases', 'Tools')
    list_filter = ('level',)


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('id', 'role', 'company', 'start_date', 'end_date')
    search_fields = ('role', 'company', 'description')
    list_filter = ('start_date', 'end_date')


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('id', 'institution', 'degree', 'start_year', 'end_year')
    search_fields = ('institution', 'degree')
    list_filter = ('start_year', 'end_year')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'created_at')
    search_fields = ('name', 'email', 'message')
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)
