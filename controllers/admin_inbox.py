import os

from flask import abort, flash, redirect, render_template, request, send_file, url_for

from app import db
from common.security import sign_cv_token, verify_cv_token
from common.utils import slugify, utcnow
from controllers.admin_helpers import admin_bp, admin_required, audit_and_revalidate
from dao.admin_dao import AdminDAO
from dao.content_dao import DivisionDAO, JobDAO
from dao.inbox_dao import InboxDAO
from models.careers import Job
from services.retention_service import RetentionService
from services.upload_service import UploadService


@admin_bp.route('/jobs', methods=['GET'])
@admin_required
def jobs_list():
    jobs = JobDAO.list_all_admin()
    return render_template('admin/jobs.html', page='jobs', jobs=jobs)


@admin_bp.route('/jobs/new', methods=['GET', 'POST'])
@admin_bp.route('/jobs/<int:job_id>', methods=['GET', 'POST'])
@admin_required
def job_edit(job_id: int | None = None):
    job = JobDAO.get_by_id(job_id) if job_id else Job()
    if job_id and not job:
        abort(404)
    divisions = DivisionDAO.list_all(visible_only=False)

    if request.method == 'POST':
        job.title = request.form.get('title', '').strip()
        job.slug = slugify(request.form.get('slug') or job.title)
        job.division_id = int(request.form['division_id']) if request.form.get('division_id') else None
        job.department = request.form.get('department', 'Engineering').strip()
        job.location = request.form.get('location', 'India').strip()
        job.remote = request.form.get('remote', 'remote')
        job.employment_type = request.form.get('employment_type', 'FULL_TIME')
        job.description_md = request.form.get('description_md', '')
        job.responsibilities_md = request.form.get('responsibilities_md', '')
        job.requirements_md = request.form.get('requirements_md', '')
        job.salary_min = int(request.form['salary_min']) if request.form.get('salary_min') else None
        job.salary_max = int(request.form['salary_max']) if request.form.get('salary_max') else None
        job.salary_currency = request.form.get('salary_currency', 'INR').strip()
        job.status = request.form.get('status', 'draft')
        job.valid_through = request.form.get('valid_through', '').strip() or None
        if job.status == 'open' and not job.posted_at:
            job.posted_at = utcnow()
        db.session.add(job)
        db.session.commit()
        audit_and_revalidate('save', 'job', job.id, tags=['jobs', f'job:{job.slug}', 'site'])
        flash(f'Saved job "{job.title}".', 'ok')
        return redirect(url_for('admin.jobs_list'))

    return render_template('admin/job_form.html', page='jobs', job=job, divisions=divisions)


@admin_bp.route('/applications', methods=['GET'])
@admin_required
def applications_list():
    status = request.args.get('status') or None
    apps = InboxDAO.list_applications(status=status)
    return render_template('admin/applications.html', page='applications', apps=apps, status=status)


@admin_bp.route('/applications/<int:app_id>', methods=['GET', 'POST'])
@admin_required
def application_detail(app_id: int):
    app_row = InboxDAO.get_application(app_id) or abort(404)
    if request.method == 'POST':
        action = request.form.get('action', 'status')
        if action == 'delete':
            disk_path = UploadService.resolve_private_cv_path(app_row.cv_path)
            if disk_path and os.path.isfile(disk_path):
                os.remove(disk_path)
            db.session.delete(app_row)
            db.session.commit()
            audit_and_revalidate('delete', 'job_application', app_id)
            flash('Application and private CV file deleted.', 'ok')
            return redirect(url_for('admin.applications_list'))
        new_status = request.form.get('status', app_row.status)
        if new_status in ('new', 'reviewing', 'shortlisted', 'rejected', 'hired'):
            app_row.status = new_status
            db.session.commit()
            audit_and_revalidate('update_status', 'job_application', app_row.id, {'status': new_status})
            flash('Application status updated.', 'ok')
        return redirect(url_for('admin.application_detail', app_id=app_row.id))

    cv_token = sign_cv_token(app_row.id)
    return render_template('admin/application_detail.html', page='applications', item=app_row, cv_token=cv_token)


@admin_bp.route('/applications/cv/<token>', methods=['GET'])
@admin_required
def download_cv(token: str):
    app_id = verify_cv_token(token, max_age_seconds=300)
    if not app_id:
        abort(403, 'Signed CV link expired. Refresh the application page and try again.')
    app_row = InboxDAO.get_application(app_id) or abort(404)
    disk_path = UploadService.resolve_private_cv_path(app_row.cv_path)
    if not disk_path:
        abort(404)
    audit_and_revalidate('download_cv', 'job_application', app_row.id)
    dl_name = app_row.cv_original_name or os.path.basename(disk_path)
    return send_file(disk_path, as_attachment=True, download_name=dl_name)


@admin_bp.route('/messages', methods=['GET'])
@admin_required
def messages_list():
    enquiry_type = request.args.get('type') or None
    status = request.args.get('status') or None
    items = InboxDAO.list_contact_messages(enquiry_type=enquiry_type, status=status)
    return render_template(
        'admin/messages.html',
        page='messages',
        items=items,
        enquiry_type=enquiry_type,
        status=status,
    )


@admin_bp.route('/messages/<int:msg_id>', methods=['GET', 'POST'])
@admin_required
def message_detail(msg_id: int):
    msg = InboxDAO.get_contact_message(msg_id) or abort(404)
    if request.method == 'POST':
        new_status = request.form.get('status', msg.status)
        if new_status in ('new', 'in_progress', 'resolved'):
            msg.status = new_status
            msg.resolved_at = utcnow() if new_status == 'resolved' else None
            db.session.commit()
            audit_and_revalidate('update_status', 'contact_message', msg.id, {'status': new_status})
            flash('Message status updated.', 'ok')
        return redirect(url_for('admin.message_detail', msg_id=msg.id))
    return render_template('admin/message_detail.html', page='messages', msg=msg)


@admin_bp.route('/audit', methods=['GET'])
@admin_required
def audit_list():
    logs = AdminDAO.list_audit_logs(limit=150)
    return render_template('admin/audit.html', page='audit', logs=logs)


@admin_bp.route('/retention/run', methods=['POST'])
@admin_required
def run_retention_now():
    summary = RetentionService.run_cleanup()
    audit_and_revalidate('run_retention', 'system', 0, diff=summary)
    flash(
        f"Retention cleanup finished: deleted {summary['deleted_applications']} expired applications, "
        f"anonymized {summary['anonymized_messages']} old messages.",
        'ok',
    )
    return redirect(url_for('admin.dashboard'))
