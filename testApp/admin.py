# books/admin.py
from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', )
    
    # ② 絞り込みフィルターを追加
    list_filter = ('published_at',)
    
    # ③ 検索ボックスの対象フィールドを指定
    search_fields = ('title', 'author')

    # ④ 自分のデータのみ表示するように制限（必要に応じて追加）
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(owner=request.user)

    # ⑤ 保存時に操作したユーザー（ログインユーザー）を自動記録（必要に応じて追加）
    def save_model(self, request, obj, form, change):
        if not obj.owner:
            obj.owner = request.user
        super().save_model(request, obj, form, change)