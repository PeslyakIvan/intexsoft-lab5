ALTER TABLE queue ADD COLUMN priority INTEGER NOT NULL DEFAULT 0;

ALTER TABLE queue ADD COLUMN room TEXT NOT NULL DEFAULT '101';

CREATE INDEX idx_queue_priority_created
    ON queue (priority DESC, created_at ASC);