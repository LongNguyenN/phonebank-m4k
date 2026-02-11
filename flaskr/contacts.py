from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for
)
from werkzeug.exceptions import abort

from flaskr.auth import login_required
from flaskr.db import get_db

bp = Blueprint('contacts', __name__)

@bp.route('/')
@login_required
def index():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, first_name, last_name, phone "
        "FROM contacts "
        "WHERE status = 'uncalled' "
        "ORDER BY created_at ASC "
        "LIMIT 1"
    )
    contact = cursor.fetchone()
    cursor.close()
    return render_template('contacts/index.html', contact=contact)

@bp.route('/log/<int:id>', methods=('POST',))
@login_required
def log_call(id):
    result = request.form['result']
    notes = request.form['notes']

    db = get_db()
    cursor = db.cursor()

    # 1. Insert call record
    cursor.execute(
        """
        INSERT INTO phonebank_calls (contact_id, volunteer_id, result, notes)
        VALUES (%s, %s, %s, %s)
        """,
        (id, g.user['id'], result, notes)
    )

    # 2. Update contact status
    cursor.execute(
        "UPDATE contacts SET status = %s WHERE id = %s",
        ('called', id)
    )

    db.commit()
    cursor.close()

    return redirect(url_for('contacts.index'))

from flask import abort

@bp.route('/create', methods=('GET', 'POST'))
@login_required
def create():

    if g.user['role'] != 'admin':
        abort(403)

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        phone = request.form['phone']
        email = request.form.get('email')

        error = None

        if not first_name or not last_name:
            error = 'First and last name are required.'
        elif not phone:
            error = 'Phone number is required.'

        if error:
            flash(error)
        else:
            db = get_db()
            cursor = db.cursor()

            cursor.execute(
                """
                INSERT INTO contacts (first_name, last_name, phone, email)
                VALUES (%s, %s, %s, %s)
                """,
                (first_name, last_name, phone, email)
            )

            db.commit()
            cursor.close()

            return redirect(url_for('contacts.create'))

    return render_template('contacts/create.html')

import csv
from io import TextIOWrapper

@bp.route('/import', methods=('GET', 'POST'))
@login_required
def import_contacts():

    if g.user['role'] != 'admin':
        abort(403)

    if request.method == 'POST':

        if 'file' not in request.files:
            flash('No file uploaded')
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        db = get_db()
        cursor = db.cursor()

        stream = TextIOWrapper(file.stream, encoding='utf-8')
        csv_reader = csv.DictReader(stream)

        for row in csv_reader:
            cursor.execute(
                """
                INSERT INTO contacts (first_name, last_name, phone, email)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    row.get('first_name'),
                    row.get('last_name'),
                    row.get('phone'),
                    row.get('email')
                )
            )

        db.commit()
        cursor.close()

        flash('Contacts imported successfully.')
        return redirect(url_for('contacts.index'))

    return render_template('contacts/import.html')

from io import StringIO
from flask import Response

@bp.route('/export')
@login_required
def export_contacts():

    if g.user['role'] != 'admin':
        abort(403)

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT id,
               first_name,
               last_name,
               phone,
               email,
               address_line1,
               city,
               state,
               zip_code,
               status,
               created_at
        FROM contacts
        ORDER BY created_at ASC
    """)

    contacts = cursor.fetchall()
    cursor.close()

    output = StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow([
        'id',
        'first_name',
        'last_name',
        'phone',
        'email',
        'address_line1',
        'city',
        'state',
        'zip_code',
        'status',
        'created_at'
    ])

    # Write rows
    for c in contacts:
        writer.writerow([
            c['id'],
            c['first_name'],
            c['last_name'],
            c['phone'],
            c['email'],
            c['address_line1'],
            c['city'],
            c['state'],
            c['zip_code'],
            c['status'],
            c['created_at']
        ])

    output.seek(0)

    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=contacts_export.csv"}
    )
