from email import message
from typing import Any
import uuid

from sqladmin import Flash
from sqladmin.filters import StaticValuesFilter, BooleanFilter

from starlette.requests import Request

from app.db.session import async_session_maker

from app.admin_panel.base import AuditedModelView

from app.products.models import Category, Product

from app.products.service import ProductService, CategoryService

class CategoryAdmin(AuditedModelView, model=Category):
    name = 'Категория'
    name_plural = 'Категории'
    icon = 'fa-solid fa-folder-tree'

    column_list = ['id','name', 'slug', 'parent', 'is_active', 'created_at']
    column_searchable_list = ['name', 'slug']
    column_sortable_list = ['name', 'slug', 'is_active', 'created_at']
    column_labels = {
        Category.id: 'ID',
        Category.name: 'Название',
        Category.slug: 'Роль',
        Category.is_active: 'Активен',
        Category.created_at: 'Дата регистрации',
        Category.description: 'Описание',
        Category.parent: 'Родитель',
    }

    form_excluded_columns = ['created_at', 'updated_at', 'products', 'children']

    async def on_model_change(
        self, data: dict, model: Any, is_created: bool, request: Request
    ) -> None:
        raw_parent = data.get('parent')

        if raw_parent:
            new_parent_id = uuid.UUID(str(raw_parent))
            category_id = None if is_created else model.id

            async with async_session_maker() as session:
                category_service = CategoryService(session)
                if await category_service.creates_category_cycle(category_id, new_parent_id):
                    message = 'Нельзя выбрать родительскую категорию: образуется цикл'
                    Flash.error(request, message)
                    raise ValueError(message)

        await super().on_model_change(data, model, is_created, request)




class ProductAdmin(AuditedModelView, model=Product):
    name = 'Товар'
    name_plural = 'Товары'
    icon = 'fa-solid fa-box'

    column_list = ['sku','name', 'slug', 'category', 'price', 'stock', 'is_active']
    column_searchable_list = ['name', 'slug', 'sku']
    column_sortable_list = ['name', 'slug', 'is_active', 'created_at']




    form_excluded_columns = ['created_at', 'updated_at']