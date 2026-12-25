import logging

from sqlalchemy.exc import OperationalError

from wxcloudrun import db
from wxcloudrun.model import Counters, Records

# 初始化日志
logger = logging.getLogger('log')


def query_counterbyid(id):
    """
    根据ID查询Counter实体
    :param id: Counter的ID
    :return: Counter实体
    """
    try:
        return Counters.query.filter(Counters.id == id).first()
    except OperationalError as e:
        logger.info("query_counterbyid errorMsg= {} ".format(e))
        return None


def delete_counterbyid(id):
    """
    根据ID删除Counter实体
    :param id: Counter的ID
    """
    try:
        counter = Counters.query.get(id)
        if counter is None:
            return
        db.session.delete(counter)
        db.session.commit()
    except OperationalError as e:
        logger.info("delete_counterbyid errorMsg= {} ".format(e))


def insert_counter(counter):
    """
    插入一个Counter实体
    :param counter: Counters实体
    """
    try:
        db.session.add(counter)
        db.session.commit()
    except OperationalError as e:
        logger.info("insert_counter errorMsg= {} ".format(e))


def update_counterbyid(counter):
    """
    根据ID更新counter的值
    :param counter实体
    """
    try:
        counter = query_counterbyid(counter.id)
        if counter is None:
            return
        db.session.flush()
        db.session.commit()
    except OperationalError as e:
        logger.info("update_counterbyid errorMsg= {} ".format(e))


def ensure_records_table():
    """确保 Records 表存在（兼容已部署但未执行建表 SQL 的服务）"""
    try:
        db.create_all()
    except OperationalError as e:
        logger.info("ensure_records_table errorMsg= {} ".format(e))
        raise


def query_all_records():
    try:
        return Records.query.order_by(Records.id.desc()).all()
    except OperationalError as e:
        logger.info("query_all_records errorMsg= {} ".format(e))
        raise


def insert_record(record):
    try:
        db.session.add(record)
        db.session.commit()
    except OperationalError as e:
        db.session.rollback()
        logger.info("insert_record errorMsg= {} ".format(e))
        raise


def delete_recordbyid(id):
    try:
        record = Records.query.get(id)
        if record is None:
            return False
        db.session.delete(record)
        db.session.commit()
        return True
    except OperationalError as e:
        db.session.rollback()
        logger.info("delete_recordbyid errorMsg= {} ".format(e))
        raise
