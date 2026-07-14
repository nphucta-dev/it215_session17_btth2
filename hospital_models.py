"""
Hospital EHR Management System - SQLAlchemy ORM Models
Thiết kế mô hình thực thể: Doctor, Patient, Insurance, Medication
Quan hệ: 1-N (Doctor-Patient), 1-1 (Patient-Insurance), N-N (Patient-Medication)
"""

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# ---------------------------------------------------------------------------
# Bảng trung gian (Association Table) cho quan hệ N-N: Patient <-> Medication
# ---------------------------------------------------------------------------
patient_medication = Table(
    "patient_medication",
    Base.metadata,
    Column("patient_id", Integer, ForeignKey("patients.id"), primary_key=True),
    Column("medication_id", Integer, ForeignKey("medications.id"), primary_key=True),
)


# ---------------------------------------------------------------------------
# Thực thể 1: Doctor (Bác sĩ)  --  quan hệ 1-N với Patient
# ---------------------------------------------------------------------------
class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(100), nullable=False)

    # Một Bác sĩ quản lý Nhiều Bệnh nhân
    patients = relationship(
        "Patient",
        back_populates="doctor",
    )


# ---------------------------------------------------------------------------
# Thực thể 2: Patient (Bệnh nhân)
# ---------------------------------------------------------------------------
class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True)
    patient_code = Column(String(100), nullable=False, unique=True)

    # Khóa ngoại của quan hệ 1-N nằm ở bảng phía "Nhiều" (Patient)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)

    # Bệnh nhân thuộc sự quản lý của Một Bác sĩ duy nhất
    doctor = relationship(
        "Doctor",
        back_populates="patients",
    )

    # Bệnh nhân sở hữu Một Sổ bảo hiểm y tế duy nhất (1-1)
    insurance = relationship(
        "Insurance",
        back_populates="patient",
        uselist=False,
    )

    # Bệnh nhân được kê Nhiều Loại thuốc điều trị (N-N)
    medications = relationship(
        "Medication",
        secondary=patient_medication,
        back_populates="patients",
    )


# ---------------------------------------------------------------------------
# Thực thể 3: Insurance (Sổ bảo hiểm y tế)  --  quan hệ 1-1 với Patient
# ---------------------------------------------------------------------------
class Insurance(Base):
    __tablename__ = "insurances"

    id = Column(Integer, primary_key=True)
    insurance_number = Column(String(100), nullable=False)
    expiry_date = Column(Date, nullable=False)

    # Khóa ngoại của quan hệ 1-1 phải có unique=True ở bảng phụ (Insurance)
    patient_id = Column(
        Integer, ForeignKey("patients.id"), nullable=False, unique=True
    )

    # Tương ứng 1-1 với Patient
    patient = relationship(
        "Patient",
        back_populates="insurance",
    )


# ---------------------------------------------------------------------------
# Thực thể 4: Medication (Thuốc điều trị)  --  quan hệ N-N với Patient
# ---------------------------------------------------------------------------
class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)

    # Một Loại thuốc có thể được kê cho Nhiều Bệnh nhân
    patients = relationship(
        "Patient",
        secondary=patient_medication,
        back_populates="medications",
    )


# ---------------------------------------------------------------------------
# Khởi tạo kết nối & tạo bảng trong MySQL
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Điều chỉnh chuỗi kết nối cho phù hợp với môi trường MySQL của bạn
    # Cần cài driver: pip install pymysql --break-system-packages
    DATABASE_URL = "mysql+pymysql://user:password@localhost:3306/hospital_db"

    engine = create_engine(DATABASE_URL, echo=True)
    Base.metadata.create_all(engine)
    print("Đã tạo thành công các bảng: doctors, patients, insurances, medications, patient_medication")
