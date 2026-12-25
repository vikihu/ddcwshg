from datetime import datetime

from wxcloudrun import db


# 计数表
class Counters(db.Model):
    # 设置结构体表格名称
    __tablename__ = 'Counters'

    # 设定结构体对应表格的字段
    id = db.Column(db.Integer, primary_key=True)
    count = db.Column(db.Integer, default=1)
    created_at = db.Column('createdAt', db.TIMESTAMP, nullable=False, default=datetime.now())
    updated_at = db.Column('updatedAt', db.TIMESTAMP, nullable=False, default=datetime.now())


# 记录表
class Records(db.Model):
    __tablename__ = 'Records'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False, default='')
    created_at = db.Column('createdAt', db.TIMESTAMP, nullable=False, default=datetime.now)


# 会员表
class Members(db.Model):
    __tablename__ = 'Members'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    level = db.Column(db.String(20), nullable=False, default='普通会员')
    points = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column('createdAt', db.TIMESTAMP, nullable=False, default=datetime.now)


# 宠物到店记录表
class Visits(db.Model):
    __tablename__ = 'Visits'

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, nullable=False)
    pet_name = db.Column('petName', db.String(50), nullable=False)
    pet_type = db.Column('petType', db.String(20), nullable=False, default='猫咪')
    service = db.Column(db.String(30), nullable=False, default='洗护')
    note = db.Column(db.Text, nullable=False, default='')
    created_at = db.Column('createdAt', db.TIMESTAMP, nullable=False, default=datetime.now)
