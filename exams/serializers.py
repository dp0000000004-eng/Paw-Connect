from .models import Semester, Syllabus , StudyVideo, StudyHandNote, PreviusPaper, RevisionModel
from rest_framework import serializers
import bleach


class SemesterSerializer(serializers.ModelSerializer):
    def validate_semester(self, value):
        return bleach.clean(value)

    class Meta:
        model = Semester
        fields = ['id', 'semester']

    extra_kwags = {
        "semester":{
            "min_value":1,
            "max_value":6
        }
    }


class StudyNotesSerializer(serializers.ModelSerializer):
    def validate_branch(self, value):
        return bleach.clean(value)
    def validate_branch(self, value):
        return bleach.clean(value)

    branch = serializers.StringRelatedField()
    class Meta:
        model = StudyHandNote
        fields = ['id', 'branch', 'semseter', 'link']

class SyllabusSerializer(serializers.ModelSerializer):

    def validate_branch(self, value):
        return bleach.clean(value)
    def validate_branch(self, value):
        return bleach.clean(value)
    def validate_link(self, value):
        return bleach.clean(value)

    branch = serializers.StringRelatedField()

    class Meta:
        model = Syllabus
        fields = ['id', 'branch', 'semester', 'link']


class StudyVideoSerializer(serializers.ModelSerializer):

    def validate_branch(self, value):
        return bleach.clean(value)
    def validate_semester(self, value):
        return bleach.clean(value)

    branch = serializers.StringRelatedField()
    class Meta:
        model = StudyVideo
        fields = ['id', 'branch', 'semseter', 'link']


class StudyRevisionSerializer(serializers.ModelSerializer):
    def validate_branch(self, value):
        return bleach.clean(value)
    def validate_semseter(self, value):
        return bleach.clean(value)

    branch = serializers.StringRelatedField()
    class Meta:
        model = RevisionModel
        fields = ['id', 'branch', 'semseter', 'link']


class StudyPreviusSerializer(serializers.ModelSerializer):
    def validate_branch(self, value):
        return bleach.clean(value)
    def validate_semseter(self, value):
        return bleach.clean(value)

    branch = serializers.StringRelatedField()
    class Meta:
        model = PreviusPaper
        fields = ['id', 'branch', 'semseter', 'link']