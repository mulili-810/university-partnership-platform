-- Generated from application metadata. MySQL 8.0.16+ / 8.4. Never drops existing data.


CREATE TABLE organization (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	organization_code VARCHAR(32) NOT NULL, 
	organization_name VARCHAR(128) NOT NULL, 
	organization_type VARCHAR(32) NOT NULL, 
	address VARCHAR(255), 
	introduction VARCHAR(2000), 
	public_phone VARCHAR(32), 
	private_phone VARCHAR(32), 
	contact_name VARCHAR(64), 
	contact_phone VARCHAR(32), 
	status VARCHAR(20) NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	updated_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (organization_code), 
	UNIQUE (organization_name), 
	CHECK (organization_type IN ('GOVERNMENT','INSTITUTION','ENTERPRISE','OTHER')), 
	CHECK (status IN ('NORMAL','DISABLED'))
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE sys_user (
	token_version INTEGER NOT NULL DEFAULT '0', 
	must_change_password BOOL NOT NULL DEFAULT '0', 
	audit_round INTEGER NOT NULL DEFAULT '1', 
	audit_submitted_at DATETIME(6) NOT NULL, 
	requested_org_id BIGINT, 
	id BIGINT NOT NULL AUTO_INCREMENT, 
	user_code VARCHAR(32) NOT NULL, 
	username VARCHAR(64) NOT NULL, 
	password_hash VARCHAR(128) NOT NULL, 
	real_name VARCHAR(64) NOT NULL, 
	`role` VARCHAR(20) NOT NULL, 
	phone VARCHAR(20), 
	email VARCHAR(128), 
	status VARCHAR(20) NOT NULL, 
	audit_status VARCHAR(20) NOT NULL, 
	audit_remark VARCHAR(255), 
	created_at DATETIME(6) NOT NULL, 
	updated_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (user_code), 
	UNIQUE (username), 
	CHECK (role IN ('ADMIN','LIAISON','TEACHER','STUDENT')), 
	CHECK (status IN ('NORMAL','DISABLED')), 
	CHECK (audit_status IN ('PENDING','APPROVED','REJECTED'))
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX ix_audit_due ON sys_user (audit_status, audit_submitted_at);


CREATE TABLE worker_state (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	checked_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id)
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE admin_notification (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	subject_id BIGINT NOT NULL, 
	audit_round INTEGER NOT NULL, 
	admin_id BIGINT NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	is_read BOOL NOT NULL, 
	resolved BOOL NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	email_status VARCHAR(20) NOT NULL, 
	attempts INTEGER NOT NULL, 
	next_attempt_at DATETIME(6) NOT NULL, 
	last_error VARCHAR(100), 
	PRIMARY KEY (id), 
	UNIQUE (subject_id, audit_round, admin_id), 
	FOREIGN KEY(subject_id) REFERENCES sys_user (id), 
	FOREIGN KEY(admin_id) REFERENCES sys_user (id)
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX ix_notification_recipient ON admin_notification (admin_id, is_read);


CREATE TABLE cooperation_resource (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	resource_code VARCHAR(32) NOT NULL, 
	organization_id BIGINT NOT NULL, 
	resource_type VARCHAR(20) NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	description VARCHAR(4000), 
	requirements VARCHAR(2000), 
	publish_user_id BIGINT NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	updated_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (resource_code), 
	FOREIGN KEY(organization_id) REFERENCES organization (id), 
	FOREIGN KEY(publish_user_id) REFERENCES sys_user (id), 
	CHECK (resource_type IN ('COOP_PROJECT','INTERNSHIP','RECRUITMENT')), 
	CHECK (status IN ('PUBLISHED','PAUSED','ENDED'))
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX ix_resource_public ON cooperation_resource (status, organization_id);


CREATE TABLE operation_log (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	user_id BIGINT, 
	operation_type VARCHAR(50) NOT NULL, 
	operation_desc VARCHAR(500), 
	target_type VARCHAR(50), 
	target_id VARCHAR(64), 
	ip_address VARCHAR(64), 
	created_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES sys_user (id)
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE organization_member (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	organization_id BIGINT NOT NULL, 
	user_id BIGINT NOT NULL, 
	member_role VARCHAR(20) NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(organization_id) REFERENCES organization (id), 
	FOREIGN KEY(user_id) REFERENCES sys_user (id), 
	UNIQUE (organization_id, user_id), 
	UNIQUE (user_id)
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE research_achievement (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	achievement_code VARCHAR(32) NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	achievement_type VARCHAR(32), 
	description VARCHAR(4000), 
	publish_user_id BIGINT NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	updated_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (achievement_code), 
	FOREIGN KEY(publish_user_id) REFERENCES sys_user (id), 
	CHECK (status IN ('PUBLISHED','HIDDEN'))
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX ix_achievement_public ON research_achievement (status);


CREATE TABLE achievement_author (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	achievement_id BIGINT NOT NULL, 
	user_id BIGINT NOT NULL, 
	author_order INTEGER NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(achievement_id) REFERENCES research_achievement (id), 
	FOREIGN KEY(user_id) REFERENCES sys_user (id), 
	UNIQUE (achievement_id, user_id), 
	UNIQUE (achievement_id, author_order), 
	CHECK (author_order >= 1)
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE cooperation_application (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	application_code VARCHAR(32) NOT NULL, 
	applicant_id BIGINT NOT NULL, 
	resource_id BIGINT, 
	achievement_id BIGINT, 
	current_version_id BIGINT, 
	status VARCHAR(20) NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	updated_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (application_code), 
	FOREIGN KEY(applicant_id) REFERENCES sys_user (id), 
	FOREIGN KEY(resource_id) REFERENCES cooperation_resource (id), 
	FOREIGN KEY(achievement_id) REFERENCES research_achievement (id), 
	UNIQUE (applicant_id, resource_id), 
	UNIQUE (applicant_id, achievement_id), 
	CHECK ((resource_id IS NOT NULL AND achievement_id IS NULL) OR (resource_id IS NULL AND achievement_id IS NOT NULL)), 
	CHECK (status IN ('PENDING','ACCEPTED','REJECTED'))
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE application_version (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	application_id BIGINT NOT NULL, 
	version_number INTEGER NOT NULL, 
	application_content VARCHAR(4000) NOT NULL, 
	is_latest BOOL NOT NULL, 
	submitted_at DATETIME(6) NOT NULL, 
	processed_at DATETIME(6), 
	processor_id BIGINT, 
	process_result VARCHAR(20), 
	process_comment VARCHAR(1000), 
	latest_application_id BIGINT GENERATED ALWAYS AS (CASE WHEN is_latest = 1 THEN application_id ELSE NULL END) STORED, 
	PRIMARY KEY (id), 
	FOREIGN KEY(application_id) REFERENCES cooperation_application (id), 
	FOREIGN KEY(processor_id) REFERENCES sys_user (id), 
	UNIQUE (application_id, version_number), 
	UNIQUE (latest_application_id), 
	CHECK (version_number >= 1), 
	CHECK (process_result IS NULL OR process_result IN ('ACCEPTED','REJECTED'))
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE message (
	id BIGINT NOT NULL AUTO_INCREMENT, 
	application_id BIGINT NOT NULL, 
	sender_id BIGINT NOT NULL, 
	receiver_id BIGINT NOT NULL, 
	content VARCHAR(2000) NOT NULL, 
	is_read BOOL NOT NULL, 
	created_at DATETIME(6) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(application_id) REFERENCES cooperation_application (id), 
	FOREIGN KEY(sender_id) REFERENCES sys_user (id), 
	FOREIGN KEY(receiver_id) REFERENCES sys_user (id)
)

 ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX ix_message_application ON message (application_id, id);