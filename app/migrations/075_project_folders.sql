ALTER TABLE events ADD COLUMN project_anchor_date TEXT
    CHECK (project_anchor_date IS NULL OR (
        event_kind = 'no_event' AND parent_event_id IS NULL
        AND project_anchor_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    ));
