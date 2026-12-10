
from rest_framework import serializers
from .models import MasStyle, Mas_TopBottom


class TopBottomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mas_TopBottom
        fields = ['topbottom_id', 'topbottom_des']


class StyleSerializer(serializers.ModelSerializer):
    topbottom_name = serializers.SerializerMethodField()

    class Meta:
        model = MasStyle
        fields = [
            'styleid',
            'styledescr',
            'prodid',
            'rem',
            'topbottom_name'
        ]

    def get_topbottom_name(self, obj):
        item = Mas_TopBottom.objects.filter(
            topbottom_id=obj.prodid
        ).first()

        return item.topbottom_des if item else ''
