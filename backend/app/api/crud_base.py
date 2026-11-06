from fastapi import Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Any, Callable, Optional

from app.db.session import get_session
from app.api.deps import get_current_user_id


class CRUDBase:
    def __init__(self, model: Any, create_schema: type, response_schema: type, prefix: str):
        self.model = model
        self.create_schema = create_schema
        self.response_schema = response_schema
        self.prefix = prefix

    def _serialize(self, obj: Any) -> dict:
        if hasattr(obj, "__dict__"):
            d = {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
            for k, v in d.items():
                if hasattr(v, "isoformat"):
                    d[k] = v.isoformat()
            return d
        return str(obj)

    def _apply_user_filter(self, query, user_id: Optional[str]):
        if user_id and hasattr(self.model, "user_id"):
            return query.filter(self.model.user_id == user_id)
        return query

    def _search_filter(self, query, search: str):
        if not search:
            return query
        string_cols = [c for c in self.model.__table__.columns if hasattr(c.type, "length")]
        if not string_cols:
            return query
        filters = [getattr(self.model, c.name).ilike(f"%{search}%") for c in string_cols]
        return query.filter(or_(*filters))

    def list_all(self, search: str = Query("", max_length=200), page: int = Query(1, ge=1), per_page: int = Query(50, ge=1, le=200), db: Session = Depends(get_session), user_id: str = Depends(get_current_user_id)):
        q = self._search_filter(db.query(self.model), search)
        q = self._apply_user_filter(q, user_id)
        items = q.order_by(self.model.id).offset((page - 1) * per_page).limit(per_page).all()
        return items

    def get_one(self, item_id: int, db: Session = Depends(get_session), user_id: str = Depends(get_current_user_id)):
        q = db.query(self.model).filter(self.model.id == item_id)
        q = self._apply_user_filter(q, user_id)
        item = q.first()
        if not item:
            raise HTTPException(404, f"{self.prefix} no encontrado")
        return item

    def _make_create_fn(self) -> Callable:
        schema = self.create_schema
        model = self.model

        def create_one(data: schema = Body(...), db: Session = Depends(get_session), user_id: str = Depends(get_current_user_id)):
            data_dict = data.model_dump()
            if hasattr(model, "user_id"):
                data_dict["user_id"] = user_id
            item = model(**data_dict)
            db.add(item)
            db.commit()
            db.refresh(item)
            return item

        create_one.__name__ = f"create_{self.prefix}"
        return create_one

    def _make_update_fn(self) -> Callable:
        schema = self.create_schema
        model = self.model
        prefix = self.prefix

        def update_one(item_id: int, data: schema = Body(...), db: Session = Depends(get_session), user_id: str = Depends(get_current_user_id)):
            q = db.query(model).filter(model.id == item_id)
            q = self._apply_user_filter(q, user_id)
            item = q.first()
            if not item:
                raise HTTPException(404, f"{prefix} no encontrado")
            for key, val in data.model_dump(exclude_unset=True).items():
                setattr(item, key, val)
            db.commit()
            db.refresh(item)
            return item

        update_one.__name__ = f"update_{self.prefix}"
        return update_one

    def delete_one(self, item_id: int, db: Session = Depends(get_session), user_id: str = Depends(get_current_user_id)):
        q = db.query(self.model).filter(self.model.id == item_id)
        q = self._apply_user_filter(q, user_id)
        item = q.first()
        if not item:
            raise HTTPException(404, f"{self.prefix} no encontrado")
        db.delete(item)
        db.commit()

    def register_routes(self, router):
        router.add_api_route(
            f"/{self.prefix}",
            self.list_all,
            methods=["GET"],
            response_model=list[self.response_schema],
        )
        router.add_api_route(
            f"/{self.prefix}/{{item_id}}",
            self.get_one,
            methods=["GET"],
            response_model=self.response_schema,
        )
        router.add_api_route(
            f"/{self.prefix}",
            self._make_create_fn(),
            methods=["POST"],
            response_model=self.response_schema,
            status_code=201,
        )
        router.add_api_route(
            f"/{self.prefix}/{{item_id}}",
            self._make_update_fn(),
            methods=["PUT"],
            response_model=self.response_schema,
        )
        router.add_api_route(
            f"/{self.prefix}/{{item_id}}",
            self.delete_one,
            methods=["DELETE"],
            status_code=204,
        )
