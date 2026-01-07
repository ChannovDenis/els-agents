// === CONSTRAINTS ===
// Ensure unique IDs
CREATE CONSTRAINT person_id_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE;
CREATE CONSTRAINT meeting_id_unique IF NOT EXISTS FOR (m:Meeting) REQUIRE m.id IS UNIQUE;
CREATE CONSTRAINT action_item_id_unique IF NOT EXISTS FOR (a:ActionItem) REQUIRE a.id IS UNIQUE;
CREATE CONSTRAINT decision_id_unique IF NOT EXISTS FOR (d:Decision) REQUIRE d.id IS UNIQUE;
CREATE CONSTRAINT content_id_unique IF NOT EXISTS FOR (c:Content) REQUIRE c.id IS UNIQUE;

// Ensure unique business keys
CREATE CONSTRAINT person_telegram_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.telegram_id IS UNIQUE;

// === INDEXES ===
// Performance optimization
CREATE INDEX meeting_datetime IF NOT EXISTS FOR (m:Meeting) ON (m.datetime);
CREATE INDEX meeting_status IF NOT EXISTS FOR (m:Meeting) ON (m.status);
CREATE INDEX action_item_status IF NOT EXISTS FOR (a:ActionItem) ON (a.status);
CREATE INDEX content_status IF NOT EXISTS FOR (c:Content) ON (c.status);
CREATE INDEX content_type IF NOT EXISTS FOR (c:Content) ON (c.type);

// === SCHEMAS DESCRIPTION (Reference) ===
// (:Person {id, telegram_id, telegram_chat_id, name, default_recorder_tool})
// (:Meeting {id, title, datetime, status, recorder_tool, transcript_url, summary, created_at})
// (:ActionItem {id, text, due_date, status})
// (:Decision {id, text})
// (:Content {id, type, title, topic, script, audio_url, video_url, status, created_at})

// Relationships:
// (:Person)-[:PARTICIPATES_IN {is_recorder: boolean}]->(:Meeting)
// (:Meeting)-[:HAS_ACTION_ITEM]->(:ActionItem)
// (:ActionItem)-[:ASSIGNED_TO]->(:Person)
// (:Meeting)-[:HAS_DECISION]->(:Decision)
// (:Person)-[:CREATED]->(:Content)
// (:Content)-[:BASED_ON]->(:Meeting)
