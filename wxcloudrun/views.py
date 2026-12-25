from datetime import datetime
from flask import render_template, request
from run import app
from wxcloudrun.dao import (
    delete_counterbyid, query_counterbyid, insert_counter, update_counterbyid,
    ensure_records_table, query_all_records, insert_record, delete_recordbyid,
)
from wxcloudrun.model import Counters, Records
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
