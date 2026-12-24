"""Project folders share collection segments and preserve their original folder year."""
import pytest

from app.database import create_planned_event, database_connection, initialize_database, list_no_event_month_targets, update_event_definition
from app.event_inventory import event_root_relative
from app.event_naming import EventNamingError, normalize_event_naming, render_project_folder_name
from app.event_structure import EventPreviewError, build_event_preview
from tests.backend.test_0263_event_inventory import seed_job
from tests.backend.test_0286_patch import _seed_family_file


def test_project_naming_parts_and_smb_rules():
    default = normalize_event_naming({})
    assert default['project_enabled'] is False
    assert render_project_folder_name('Coast', '2026-07-20', default) == 'Project - Coast'
    for key, part in (('year', '2026'), ('month', '07'), ('day', '20')):
        naming = {f'project_include_{key}': True, 'project_include_label': False}
        assert render_project_folder_name('Coast', '2026-07-20', naming) == f'{part} - Coast'
    with pytest.raises(ValueError):
        render_project_folder_name('a:b', '2026-07-20', default)
    with pytest.raises(EventNamingError):
        render_project_folder_name('Coast', '2026-02-29', default)


def test_projects_share_segments_and_hold_the_first_folder_year(tmp_path):
    db = tmp_path / 'project.sqlite3'
    initialize_database(db)
    naming = normalize_event_naming({'project_enabled': True, 'project_include_year': True,
                                     'project_include_month': True, 'project_include_day': True})
    days = ['2025-11-02', '2026-12-30', '2027-01-03', '2026-12-31', '2026-12-25']
    families = []
    with database_connection(db) as connection:
        seed_job(connection, 'j')
        for day in days:
            fid, _ = _seed_family_file(connection, job_id='j', stem=day,
                                       capture=f'{day}T08:30:00', current_path=f'Work/{day}.JPG', content=day.encode())
            families.append({'family_id': fid, 'selected_capture_time': f'{day}T08:30:00', 'day_key': day, 'file_count': 1})

    def preview(name, dates, **kwargs):
        return build_event_preview({'event_kind': 'no_event', 'event_name': name, 'project': True,
                                    'folder_naming': naming, **kwargs,
                                    'no_event_segments': [{'day_key': day, 'start_time': '08:00', 'end_time': '09:00'}
                                                          for day in dates]}, families)

    with pytest.raises(EventPreviewError, match='deaktiviert'):
        preview('Coast', days[1:3], folder_naming={})
    original = preview('Coast', days[1:3])
    event = create_planned_event(db, 'j', original)['parent_event']
    assert str(event_root_relative(event)) == '2026/2026-12-30 - Project - Coast'
    assert len(original['selected_family_ids']) == 2
    second = create_planned_event(db, 'j', preview('City', [days[3]]))['parent_event']
    assert second['project_anchor_date'] == days[3]
    ordinary = preview('unused', [days[4]], project=False)
    collection = create_planned_event(db, 'j', ordinary)['parent_event']
    assert [row['id'] for row in list_no_event_month_targets(db, ['2026-12'])] == [collection['id']]

    changed = preview('Coast', days[:3], project_anchor_date=event['project_anchor_date'],
                      folder_naming={**naming, 'project_enabled': False})
    result = update_event_definition(db, 'j', event['id'], changed, expected_revision=event['revision'],
                                     event_name='Coast', notes='')
    assert result['event']['start_datetime'] == '2025-11-02T08:00:00'
    assert event_root_relative(result['event']) == event_root_relative(event)
    assert len(changed['selected_family_ids']) == 3
