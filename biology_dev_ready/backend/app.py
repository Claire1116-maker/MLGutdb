from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# 数据库配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'mlgut.db')

def get_db_connection():
    """获取数据库连接"""
    if not os.path.exists(DATABASE_PATH):
        raise FileNotFoundError(f"数据库文件不存在: {DATABASE_PATH}")

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/microorganisms', methods=['GET', 'POST'])
def microorganisms():
    """获取微生物列表或创建新记录"""
    if request.method == 'GET':
        return get_microorganisms()
    elif request.method == 'POST':
        return create_microorganism()

def get_microorganisms():
    """获取微生物数据列表"""
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        microorganism = request.args.get('microorganism', '')
        change_direction = request.args.get('relative_abundance_change', '')
        significance = request.args.get('significance_level', '')
        evidence = request.args.get('experimental_evidence', '')
        min_score = request.args.get('min_score', 0, type=float)

        # 构建基础查询
        base_query = """
        SELECT
            id, microorganism, microorganism_id, relative_abundance_change,
            pubmed_id, relevance_score, main_pathway, main_metabolite,
            experimental_evidence, significance_level, fold_change,
            p_value, created_at
        FROM microorganism_alzheimer
        WHERE 1=1
        """

        params = []

        # 添加筛选条件
        if microorganism:
            base_query += " AND microorganism LIKE ?"
            params.append(f'%{microorganism}%')

        if change_direction:
            base_query += " AND relative_abundance_change = ?"
            params.append(change_direction)

        if significance:
            base_query += " AND significance_level = ?"
            params.append(significance)

        if evidence:
            base_query += " AND experimental_evidence = ?"
            params.append(evidence)

        if min_score > 0:
            base_query += " AND relevance_score >= ?"
            params.append(min_score)

        # 获取总数
        count_query = f"SELECT COUNT(*) as total FROM ({base_query})"
        conn = get_db_connection()
        total_result = conn.execute(count_query, params).fetchone()
        total = total_result['total'] if total_result else 0

        # 添加分页和排序
        offset = (page - 1) * page_size
        final_query = base_query + " ORDER BY relevance_score DESC LIMIT ? OFFSET ?"
        params.extend([page_size, offset])

        # 执行查询
        microorganisms = conn.execute(final_query, params).fetchall()
        conn.close()

        result = [dict(row) for row in microorganisms]

        return jsonify({
            'success': True,
            'data': result,
            'pagination': {
                'total': total,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/microorganisms/<int:id>', methods=['GET', 'PUT', 'DELETE'])
def microorganism_detail(id):
    """获取、更新或删除单个微生物记录"""
    if request.method == 'GET':
        return get_microorganism_detail(id)
    elif request.method == 'PUT':
        return update_microorganism(id)
    elif request.method == 'DELETE':
        return delete_microorganism(id)

def get_microorganism_detail(id):
    """获取单个微生物的详细信息"""
    try:
        conn = get_db_connection()
        microorganism = conn.execute(
            'SELECT * FROM microorganism_alzheimer WHERE id = ?', (id,)
        ).fetchone()
        conn.close()

        if microorganism is None:
            return jsonify({
                'success': False,
                'error': '微生物记录不存在'
            }), 404

        return jsonify({
            'success': True,
            'data': dict(microorganism)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def create_microorganism():
    """创建新的微生物记录"""
    try:
        data = request.get_json()

        required_fields = ['microorganism', 'microorganism_id', 'relative_abundance_change']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({
                    'success': False,
                    'error': f'缺少必填字段: {field}'
                }), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # 构建插入语句
        fields = []
        values = []
        placeholders = []

        for field, value in data.items():
            fields.append(field)
            values.append(value)
            placeholders.append('?')

        query = f"INSERT INTO microorganism_alzheimer ({', '.join(fields)}) VALUES ({', '.join(placeholders)})"

        cursor.execute(query, values)
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()

        return jsonify({
            'success': True,
            'data': {'id': new_id},
            'message': '记录创建成功'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def update_microorganism(id):
    """更新微生物记录"""
    try:
        data = request.get_json()

        conn = get_db_connection()

        # 检查记录是否存在
        existing = conn.execute(
            'SELECT id FROM microorganism_alzheimer WHERE id = ?', (id,)
        ).fetchone()

        if not existing:
            conn.close()
            return jsonify({
                'success': False,
                'error': '记录不存在'
            }), 404

        # 构建更新语句
        updates = []
        values = []

        for field, value in data.items():
            if field != 'id':  # 不更新ID
                updates.append(f"{field} = ?")
                values.append(value)

        values.append(id)  # WHERE 条件

        query = f"UPDATE microorganism_alzheimer SET {', '.join(updates)} WHERE id = ?"

        conn.execute(query, values)
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': '记录更新成功'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def delete_microorganism(id):
    """删除微生物记录"""
    try:
        conn = get_db_connection()

        # 检查记录是否存在
        existing = conn.execute(
            'SELECT id FROM microorganism_alzheimer WHERE id = ?', (id,)
        ).fetchone()

        if not existing:
            conn.close()
            return jsonify({
                'success': False,
                'error': '记录不存在'
            }), 404

        conn.execute('DELETE FROM microorganism_alzheimer WHERE id = ?', (id,))
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': '记录删除成功'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 批量操作
@app.route('/api/microorganisms/batch', methods=['POST', 'DELETE'])
def batch_operations():
    """批量操作"""
    if request.method == 'POST':
        return batch_create()
    elif request.method == 'DELETE':
        return batch_delete()

def batch_create():
    """批量创建记录"""
    try:
        data = request.get_json()
        records = data.get('records', [])

        if not records:
            return jsonify({
                'success': False,
                'error': '没有提供记录数据'
            }), 400

        conn = get_db_connection()
        cursor = conn.cursor()

        success_count = 0
        errors = []

        for i, record in enumerate(records):
            try:
                required_fields = ['microorganism', 'microorganism_id', 'relative_abundance_change']
                for field in required_fields:
                    if field not in record or not record[field]:
                        errors.append(f'记录 {i+1}: 缺少必填字段 {field}')
                        continue

                fields = list(record.keys())
                values = list(record.values())
                placeholders = ['?' for _ in fields]

                query = f"INSERT INTO microorganism_alzheimer ({', '.join(fields)}) VALUES ({', '.join(placeholders)})"
                cursor.execute(query, values)
                success_count += 1

            except Exception as e:
                errors.append(f'记录 {i+1}: {str(e)}')

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'data': {
                'success_count': success_count,
                'error_count': len(errors),
                'errors': errors
            },
            'message': f'成功创建 {success_count} 条记录，失败 {len(errors)} 条'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def batch_delete():
    """批量删除记录"""
    try:
        data = request.get_json()
        ids = data.get('ids', [])

        if not ids:
            return jsonify({
                'success': False,
                'error': '没有提供要删除的ID'
            }), 400

        conn = get_db_connection()

        # 使用 IN 语句批量删除
        placeholders = ','.join('?' for _ in ids)
        query = f"DELETE FROM microorganism_alzheimer WHERE id IN ({placeholders})"

        result = conn.execute(query, ids)
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'data': {
                'deleted_count': result.rowcount
            },
            'message': f'成功删除 {result.rowcount} 条记录'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/search/microorganisms', methods=['GET'])
def search_microorganisms():
    """专门为搜索页面提供的搜索接口"""
    try:
        # 获取查询参数
        query = request.args.get('q', '')  # 搜索关键词
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)

        print(f"搜索请求 - 关键词: {query}, 页码: {page}, 页大小: {page_size}")

        # 构建基础查询 - 搜索多个字段
        base_query = """
        SELECT
            id, microorganism, microorganism_id, relative_abundance_change,
            pubmed_id, relevance_score, main_pathway, main_metabolite,
            experimental_evidence, significance_level, fold_change,
            p_value, created_at
        FROM microorganism_alzheimer
        WHERE 1=1
        """

        params = []

        # 添加搜索条件 - 搜索多个字段
        if query:
            base_query += """
                AND (microorganism LIKE ?
                     OR microorganism_id LIKE ?
                     OR main_pathway LIKE ?
                     OR main_metabolite LIKE ?)
            """
            search_pattern = f'%{query}%'
            params.extend([search_pattern, search_pattern, search_pattern, search_pattern])
            print(f"搜索模式: {search_pattern}")

        # 获取总数
        count_query = f"SELECT COUNT(*) as total FROM ({base_query})"
        conn = get_db_connection()
        total_result = conn.execute(count_query, params).fetchone()
        total = total_result['total'] if total_result else 0

        print(f"搜索到总记录数: {total}")

        # 添加分页和排序
        offset = (page - 1) * page_size
        final_query = base_query + " ORDER BY relevance_score DESC LIMIT ? OFFSET ?"
        params.extend([page_size, offset])

        # 执行查询
        microorganisms = conn.execute(final_query, params).fetchall()
        conn.close()

        result = [dict(row) for row in microorganisms]
        print(f"返回搜索结果条数: {len(result)}")

        return jsonify({
            'success': True,
            'data': result,
            'pagination': {
                'total': total,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size
            }
        })

    except Exception as e:
        print(f"搜索错误: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    data_dir = os.path.join(BASE_DIR, 'data')
    os.makedirs(data_dir, exist_ok=True)

    print(f"数据库路径: {DATABASE_PATH}")
    print(f"数据库文件存在: {os.path.exists(DATABASE_PATH)}")

    app.run(debug=True, port=5000, host='0.0.0.0')