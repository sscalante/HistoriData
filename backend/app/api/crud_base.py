from fastapi import Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Any

from app.db.session import get_session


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

    def _search_filter(self, query, search: str):
        if not search:
            return query
        string_cols = [c for c in self.model.__table__.columns if hasattr(c.type, "length")]
        if not string_cols:
            return query
        filters = [getattr(self.model, c.name).ilike(f"%{search}%") for c in string_cols]
        return query.filter(or_(*filters))

    def list_all(self, search: str = Query("", max_length=200), page: int = Query(1, ge=1), per_page: int = Query(50, ge=1, le=200), db: Session = Depends(get_session)):
        q = self._search_filter(db.query(self.model), search)
        items = q.order_by(self.model.id).offset((page - 1) * per_page).limit(per_page).all()
        return items

    def get_one(self, item_id: int, db: Session = Depends(get_session)):
        item = db.query(self.model).filter(self.model.id == item_id).first()
        if not item:
            raise HTTPException(404, f"{self.prefix} no encontrado")
        return item

    def create_one(self, data: Any, db: Session = Depends(get_session)):
        item = self.model(**data.model_dump())
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def update_one(self, item_id: int, data: Any, db: Session = Depends(get_session)):
        item = db.query(self.model).filter(self.model.id == item_id).first()
        if not item:
            raise HTTPException(404, f"{self.prefix} no encontrado")
        for key, val in data.model_dump(exclude_unset=True).items():
            setattr(item, key, val)
        db.commit()
        db.refresh(item)
        return item

    def delete_one(self, item_id: int, db: Session = Depends(get_session)):
        item = db.query(self.model).filter(self.model.id == item_id).first()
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
            self.create_one,
            methods=["POST"],
            response_model=self.response_schema,
            status_code=201,
        )
        router.add_api_route(
            f"/{self.prefix}/{{item_id}}",
            self.update_one,
            methods=["PUT"],
            response_model=self.response_schema,
        )
        router.add_api_route(
            f"/{self.prefix}/{{item_id}}",
            self.delete_one,
            methods=["DELETE"],
            status_code=204,
        )
