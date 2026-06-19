import logging

from authx import RequestToken
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse

from schemas.services import ServiceCreate, ServiceRead, ServiceUpdate
from services.pdf_generator import generate_services_report
from services.services import HotelServiceService, get_hotel_service
from utils.security import security

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/services", tags=["Services"])


@router.get("/{service_id}", response_model=ServiceRead)
async def get_service(
    service_id: int,
    service_handler: HotelServiceService = Depends(get_hotel_service),
):
    try:
        return await service_handler.get_all()
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed to get hotel services")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get services",
        ) from exc


@router.get("/{service_id}", response_model=ServiceRead)
async def get_service(
    service_id: int,
    service_handler: HotelServiceService = Depends(get_hotel_service),
):
    try:
        service = await service_handler.get_by_id(service_id=service_id)
        if not service:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Service not found",
            )
        return service
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed to get service with id %d", service_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get service",
        ) from exc


@router.post("/", response_model=ServiceRead, status_code=status.HTTP_201_CREATED)
async def create_service(
    service_data: ServiceCreate,
    service_handler: HotelServiceService = Depends(get_hotel_service),
):
    try:
        return await service_handler.create(data=service_data)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed to create hotel service")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create service",
        ) from exc


@router.put("/{service_id}", response_model=ServiceRead)
async def update_service(
    service_id: int,
    service_update: ServiceUpdate,
    service_handler: HotelServiceService = Depends(get_hotel_service),
):
    try:
        service = await service_handler.update(
            service_id=service_id, data=service_update
        )
        if not service:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Service not found",
            )
        return service
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed to update service with id %s", service_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update service",
        ) from exc


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service(
    service_id: int,
    service_handler: HotelServiceService = Depends(get_hotel_service),
):
    try:
        deleted = await service_handler.delete(service_id=service_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Service not found",
            )
        return None
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed to delete service with id %s", service_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete service",
        ) from exc


@router.get("/report/pdf", response_class=FileResponse)
async def get_services_report(
    service_handler: HotelServiceService = Depends(get_hotel_service),
):
    try:
        services = await service_handler.get_all()

        filename = "hotel_services_report.pdf"
        filepath = generate_services_report(
            filename=filename,
            report_title="Hotel Services Actual Report",
            services_list=services,
        )

        return FileResponse(
            path=filepath,
            filename=filename,
            media_type="application/pdf",
        )
    except Exception as exc:
        logger.exception("Failed to generate PDF report")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate report",
        ) from exc
    # 1. Захищений ендпойнт створення (Потрібен просто валідний токен)


@router.post("/", response_model=ServiceRead, status_code=status.HTTP_201_CREATED)
async def create_service(
    service_data: ServiceCreate,
    service_handler: HotelServiceService = Depends(get_hotel_service),
    token: RequestToken = Depends(
        security.access_token_required
    ),  # Залежність AuthX [cite: 349, 356]
):
    try:
        # Код виконається лише якщо токен валідний [cite: 358]
        return await service_handler.create(data=service_data)
    except Exception as exc:
        logger.exception("Failed to create hotel service")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create service",
        ) from exc


# 2. Захищений ендпойнт видалення з рольовою моделлю (Тільки для admin)
@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service(
    service_id: int,
    service_handler: HotelServiceService = Depends(get_hotel_service),
    token: RequestToken = Depends(
        security.access_token_required
    ),  # Залежність AuthX [cite: 349]
):
    try:
        # Зчитуємо роль користувача, яку ми зашили в токен при логіні [cite: 360, 372]
        user_role = token.extra.get("role")

        # Перевіряємо роль: якщо не адмін — віддаємо 403 помилку прав доступу
        if user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden: Only administrators can delete hotel services",  #
            )

        deleted = await service_handler.delete(service_id=service_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Service not found",
            )
        return None
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Failed to delete service with id %s", service_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete service",
        ) from exc
