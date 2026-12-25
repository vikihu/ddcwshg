from datetime import datetime
from flask import render_template, request
from run import app
from wxcloudrun import db
from wxcloudrun.dao import (
    delete_counterbyid, query_counterbyid, insert_counter, update_counterbyid,
    ensure_records_table, query_all_records, insert_record, delete_recordbyid,
    ensure_tables, query_all_members, find_memberbyid, insert_member, delete_memberbyid,
    query_all_visits, insert_visit, delete_visitbyid,
)
from wxcloudrun.model import Counters, Records, Members, Visits
from wxcloudrun.response import make_succ_empty_response, make_succ_response, make_err_response


@app.route('/')
def index():
    """
    :return: 返回index页面
    """
    return render_template('index.html')


@app.route('/api/count', methods=['POST'])
def count():
    """
    :return:计数结果/清除结果
    """

    # 获取请求体参数
    params = request.get_json()

    # 检查action参数
    if 'action' not in params:
        return make_err_response('缺少action参数')

    # 按照不同的action的值，进行不同的操作
    action = params['action']

    # 执行自增操作
    if action == 'inc':
        counter = query_counterbyid(1)
        if counter is None:
            counter = Counters()
            counter.id = 1
            counter.count = 1
            counter.created_at = datetime.now()
            counter.updated_at = datetime.now()
            insert_counter(counter)
        else:
            counter.id = 1
            counter.count += 1
            counter.updated_at = datetime.now()
            update_counterbyid(counter)
        return make_succ_response(counter.count)

    # 执行清0操作
    elif action == 'clear':
        delete_counterbyid(1)
        return make_succ_empty_response()

    # action参数错误
    else:
        return make_err_response('action参数错误')


@app.route('/api/count', methods=['GET'])
def get_count():
    """
    :return: 计数的值
    """
    counter = Counters.query.filter(Counters.id == 1).first()
    return make_succ_response(0) if counter is None else make_succ_response(counter.count)


def _record_to_dict(record):
    return {
        'id': record.id,
        'title': record.title,
        'content': record.content,
        'createdAt': record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else '',
    }


@app.route('/api/records', methods=['GET'])
def get_records():
    try:
        ensure_records_table()
        return make_succ_response([_record_to_dict(r) for r in query_all_records()])
    except Exception as e:
        return make_err_response('查询失败：{}'.format(e))


@app.route('/api/records', methods=['POST'])
def create_record():
    params = request.get_json(silent=True) or {}
    title = str(params.get('title', '')).strip()
    content = str(params.get('content', '')).strip()
    if not title:
        return make_err_response('缺少title参数')
    if len(title) > 200 or len(content) > 2000:
        return make_err_response('内容超长')
    try:
        ensure_records_table()
        record = Records(title=title, content=content)
        insert_record(record)
        return make_succ_response(_record_to_dict(record))
    except Exception as e:
        return make_err_response('保存失败：{}'.format(e))


@app.route('/api/records/<int:record_id>', methods=['DELETE'])
def remove_record(record_id):
    try:
        ensure_records_table()
        if not delete_recordbyid(record_id):
            return make_err_response('记录不存在')
        return make_succ_empty_response()
    except Exception as e:
        return make_err_response('删除失败：{}'.format(e))


LEVELS = ('普通会员', '银卡会员', '金卡会员', '钻石会员')
PET_TYPES = ('猫咪', '狗狗', '小宠', '其他')
SERVICES = ('洗护', '美容', '寄养', '诊疗', '其他')


def _fmt_time(value):
    return value.strftime('%Y-%m-%d %H:%M:%S') if value else ''


def _member_to_dict(member, visit_count=0):
    return {
        'id': member.id,
        'name': member.name,
        'phone': member.phone,
        'level': member.level,
        'points': member.points or 0,
        'visitCount': visit_count,
        'createdAt': _fmt_time(member.created_at),
    }


def _visit_to_dict(visit, member_name='', member_phone=''):
    return {
        'id': visit.id,
        'memberId': visit.member_id,
        'memberName': member_name,
        'memberPhone': member_phone,
        'petName': visit.pet_name,
        'petType': visit.pet_type,
        'service': visit.service,
        'note': visit.note,
        'createdAt': _fmt_time(visit.created_at),
    }


@app.route('/api/members', methods=['GET'])
def get_members():
    try:
        ensure_tables()
        visit_counts = {}
        for v in query_all_visits():
            visit_counts[v.member_id] = visit_counts.get(v.member_id, 0) + 1
        return make_succ_response([_member_to_dict(m, visit_counts.get(m.id, 0))
                                   for m in query_all_members()])
    except Exception as e:
        return make_err_response('查询会员失败：{}'.format(e))


@app.route('/api/members', methods=['POST'])
def create_member():
    params = request.get_json(silent=True) or {}
    name = str(params.get('name', '')).strip()
    phone = str(params.get('phone', '')).strip()
    level = str(params.get('level', '普通会员')).strip()
    points = params.get('points', 0)
    if not name or not phone:
        return make_err_response('请填写姓名和手机号')
    if len(name) > 50 or len(phone) > 30:
        return make_err_response('姓名或手机号过长')
    if level not in LEVELS:
        return make_err_response('会员等级无效')
    try:
        points = int(points)
        if points < 0:
            raise ValueError()
    except (TypeError, ValueError):
        return make_err_response('积分需为非负整数')
    try:
        ensure_tables()
        member = Members(name=name, phone=phone, level=level, points=points)
        insert_member(member)
        return make_succ_response(_member_to_dict(member))
    except Exception as e:
        return make_err_response('保存会员失败：{}'.format(e))


@app.route('/api/members/<int:member_id>', methods=['PUT'])
def update_member(member_id):
    params = request.get_json(silent=True) or {}
    try:
        ensure_tables()
        member = find_memberbyid(member_id)
        if member is None:
            return make_err_response('会员不存在')
        name = str(params.get('name', member.name)).strip()
        phone = str(params.get('phone', member.phone)).strip()
        level = str(params.get('level', member.level)).strip()
        points = params.get('points', member.points)
        if not name or not phone or len(name) > 50 or len(phone) > 30:
            return make_err_response('姓名或手机号无效')
        if level not in LEVELS:
            return make_err_response('会员等级无效')
        points = int(points)
        if points < 0:
            return make_err_response('积分需为非负整数')
        member.name, member.phone, member.level, member.points = name, phone, level, points
        db.session.commit()
        return make_succ_response(_member_to_dict(member))
    except (TypeError, ValueError):
        return make_err_response('积分需为非负整数')
    except Exception as e:
        return make_err_response('更新会员失败：{}'.format(e))


@app.route('/api/members/<int:member_id>', methods=['DELETE'])
def remove_member(member_id):
    try:
        ensure_tables()
        if not delete_memberbyid(member_id):
            return make_err_response('会员不存在')
        return make_succ_empty_response()
    except Exception as e:
        return make_err_response('删除会员失败：{}'.format(e))


@app.route('/api/visits', methods=['GET'])
def get_visits():
    try:
        ensure_tables()
        members = {m.id: m for m in query_all_members()}
        return make_succ_response([
            _visit_to_dict(v, members[v.member_id].name, members[v.member_id].phone)
            if v.member_id in members else _visit_to_dict(v)
            for v in query_all_visits()
        ])
    except Exception as e:
        return make_err_response('查询到店记录失败：{}'.format(e))


@app.route('/api/visits', methods=['POST'])
def create_visit():
    params = request.get_json(silent=True) or {}
    try:
        member_id = int(params.get('memberId'))
    except (TypeError, ValueError):
        return make_err_response('请选择会员')
    pet_name = str(params.get('petName', '')).strip()
    pet_type = str(params.get('petType', '猫咪')).strip()
    service = str(params.get('service', '洗护')).strip()
    note = str(params.get('note', '')).strip()
    if not pet_name or len(pet_name) > 50 or len(note) > 1000:
        return make_err_response('请填写宠物昵称，且内容长度不超过限制')
    if pet_type not in PET_TYPES or service not in SERVICES:
        return make_err_response('宠物类型或服务项目无效')
    try:
        ensure_tables()
        member = find_memberbyid(member_id)
        if member is None:
            return make_err_response('会员不存在')
        visit = Visits(member_id=member_id, pet_name=pet_name,
                       pet_type=pet_type, service=service, note=note)
        insert_visit(visit, member)
        return make_succ_response(_visit_to_dict(visit, member.name, member.phone))
    except Exception as e:
        return make_err_response('登记失败：{}'.format(e))


@app.route('/api/visits/<int:visit_id>', methods=['DELETE'])
def remove_visit(visit_id):
    try:
        ensure_tables()
        if not delete_visitbyid(visit_id):
            return make_err_response('到店记录不存在')
        return make_succ_empty_response()
    except Exception as e:
        return make_err_response('删除记录失败：{}'.format(e))
