import logging

from sqlalchemy.exc import OperationalError

from wxcloudrun import db
from wxcloudrun.model import Counters, Records, Members, Visits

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


def ensure_tables():
    """确保所有表存在（兼容已部署但未执行新表 SQL 的服务）"""
    try:
        db.create_all()
    except OperationalError as e:
        logger.info("ensure_tables errorMsg= {} ".format(e))
        raise


def query_all_members():
    try:
        return Members.query.order_by(Members.id.desc()).all()
    except OperationalError as e:
        logger.info("query_all_members errorMsg= {} ".format(e))
        raise


def find_memberbyid(id):
    try:
        return Members.query.get(id)
    except OperationalError as e:
        logger.info("find_memberbyid errorMsg= {} ".format(e))
        raise


def insert_member(member):
    try:
        db.session.add(member)
        db.session.commit()
    except OperationalError as e:
        db.session.rollback()
        logger.info("insert_member errorMsg= {} ".format(e))
        raise


def delete_memberbyid(id):
    """删除会员及其关联到店记录"""
    try:
        member = Members.query.get(id)
        if member is None:
            return False
        Visits.query.filter(Visits.member_id == id).delete(synchronize_session=False)
        db.session.delete(member)
        db.session.commit()
        return True
    except OperationalError as e:
        db.session.rollback()
        logger.info("delete_memberbyid errorMsg= {} ".format(e))
        raise


def query_all_visits():
    try:
        return Visits.query.order_by(Visits.id.desc()).all()
    except OperationalError as e:
        logger.info("query_all_visits errorMsg= {} ".format(e))
        raise


def insert_visit(visit, member):
    """写入到店记录并为会员累计积分"""
    try:
        member.points = (member.points or 0) + 10
        db.session.add(visit)
        db.session.commit()
    except OperationalError as e:
        db.session.rollback()
        logger.info("insert_visit errorMsg= {} ".format(e))
        raise


def delete_visitbyid(id):
    try:
        visit = Visits.query.get(id)
        if visit is None:
            return False
        member = Members.query.get(visit.member_id)
        if member is not None:
            member.points = max(0, (member.points or 0) - 10)
        db.session.delete(visit)
        db.session.commit()
        return True
    except OperationalError as e:
        db.session.rollback()
        logger.info("delete_visitbyid errorMsg= {} ".format(e))
        raise
