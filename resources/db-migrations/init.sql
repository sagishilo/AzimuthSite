DROP TABLE IF EXISTS recommended_role;
DROP TABLE IF EXISTS favorites_roles;
DROP TABLE IF EXISTS user_questionnaires;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS role;
DROP TABLE IF EXISTS actual_placements;

CREATE TABLE users(
    id INT(11) NOT NULL AUTO_INCREMENT,
    full_name VARCHAR(300) NOT NULL DEFAULT "",
    address VARCHAR(300) NOT NULL DEFAULT "",
    user_name VARCHAR(300) UNIQUE NOT NULL DEFAULT "",
    hashed_password VARCHAR(300) NOT NULL DEFAULT "",
    sex VARCHAR(10) DEFAULT "",
    profile INT(11) DEFAULT 0,
    defect_section VARCHAR(300) DEFAULT "",
    instructional_score TINYINT UNSIGNED DEFAULT 0 CHECK (instructional_score BETWEEN 0 AND 5),
    command_score TINYINT UNSIGNED DEFAULT 0 CHECK (command_score BETWEEN 0 AND 5),
    attention_score TINYINT UNSIGNED DEFAULT 0 CHECK (attention_score BETWEEN 0 AND 5),
    technical_operation_score TINYINT UNSIGNED DEFAULT 0 CHECK (technical_operation_score BETWEEN 0 AND 5),
    human_care_score TINYINT UNSIGNED DEFAULT 0 CHECK (human_care_score BETWEEN 0 AND 5),
    investment_and_perseverance_score TINYINT UNSIGNED DEFAULT 0 CHECK (investment_and_perseverance_score BETWEEN 0 AND 5),
    spatial_perception_score TINYINT UNSIGNED DEFAULT 0 CHECK (spatial_perception_score BETWEEN 0 AND 5),
    information_processing_score TINYINT UNSIGNED DEFAULT 0 CHECK (information_processing_score BETWEEN 0 AND 5),
    framework_behavior_score TINYINT UNSIGNED DEFAULT 0 CHECK (framework_behavior_score BETWEEN 0 AND 5), -- תוקן כאן
    management_and_organization_score TINYINT UNSIGNED DEFAULT 0 CHECK (management_and_organization_score BETWEEN 0 AND 5),
    teamwork_score TINYINT UNSIGNED DEFAULT 0 CHECK (teamwork_score BETWEEN 0 AND 5),
    maturity_score TINYINT UNSIGNED DEFAULT 0 CHECK (maturity_score BETWEEN 0 AND 5),
    PRIMARY KEY (id)
);

CREATE TABLE role(
    id INT(11) NOT NULL AUTO_INCREMENT,
    role_name VARCHAR(300) UNIQUE NOT NULL DEFAULT "",
    info TEXT NOT NULL,
    min_profile INT(11) NOT NULL DEFAULT 0,
    close_base BOOLEAN NOT NULL DEFAULT TRUE,
    combat_role BOOLEAN NOT NULL DEFAULT FALSE,
    location VARCHAR(500) NOT NULL DEFAULT "",
    role_image_url VARCHAR(300),
    role_summary TEXT,
    PRIMARY KEY (id)
);

CREATE TABLE user_questionnaires (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    is_closed_base BOOLEAN DEFAULT FALSE,
    is_combat_service BOOLEAN DEFAULT FALSE,
    is_longer_service BOOLEAN DEFAULT FALSE,
    is_leadership_ready BOOLEAN DEFAULT FALSE,
    is_close_to_home BOOLEAN DEFAULT FALSE,
    is_gender_unit BOOLEAN DEFAULT FALSE,
    languages VARCHAR(255) DEFAULT "",
    interests TEXT,
    professional_background TEXT,
    motivation_score TINYINT UNSIGNED DEFAULT 0 CHECK (motivation_score <= 5),
    rank_friends_for_life TINYINT UNSIGNED DEFAULT 0 CHECK (rank_friends_for_life <= 5),
    rank_money TINYINT UNSIGNED DEFAULT 0 CHECK (rank_money <= 5),
    rank_profession_for_life TINYINT UNSIGNED DEFAULT 0 CHECK (rank_profession_for_life <= 5),
    rank_tech_knowledge TINYINT UNSIGNED DEFAULT 0 CHECK (rank_tech_knowledge <= 5),
    rank_physical_fitness TINYINT UNSIGNED DEFAULT 0 CHECK (rank_physical_fitness <= 5),
    summary_text TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE recommended_role(
    id INT(11) NOT NULL AUTO_INCREMENT,
    role_id INT(11) NOT NULL,
    questionnaire_id INT(11) NOT NULL,
    user_id INT(11) NOT NULL,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    FOREIGN KEY (role_id) REFERENCES role(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (questionnaire_id) REFERENCES user_questionnaires(id) ON DELETE CASCADE
);


CREATE TABLE favorites_roles(
    id INT(11) NOT NULL AUTO_INCREMENT,
    role_id INT(11) NOT NULL,
    user_id INT(11) NOT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES role(id) ON DELETE CASCADE
);



CREATE TABLE actual_placements (
    id INT(11) NOT NULL AUTO_INCREMENT,
    sex VARCHAR(10) DEFAULT "",
    profile INT(11) DEFAULT 0,
    defect_section VARCHAR(300) DEFAULT "",
    instructional_score TINYINT UNSIGNED DEFAULT 0 CHECK (instructional_score BETWEEN 0 AND 5),
    command_score TINYINT UNSIGNED DEFAULT 0 CHECK (command_score BETWEEN 0 AND 5),
    attention_score TINYINT UNSIGNED DEFAULT 0 CHECK (attention_score BETWEEN 0 AND 5),
    technical_operation_score TINYINT UNSIGNED DEFAULT 0 CHECK (technical_operation_score BETWEEN 0 AND 5),
    human_care_score TINYINT UNSIGNED DEFAULT 0 CHECK (human_care_score BETWEEN 0 AND 5),
    investment_and_perseverance_score TINYINT UNSIGNED DEFAULT 0 CHECK (investment_and_perseverance_score BETWEEN 0 AND 5),
    spatial_perception_score TINYINT UNSIGNED DEFAULT 0 CHECK (spatial_perception_score BETWEEN 0 AND 5),
    information_processing_score TINYINT UNSIGNED DEFAULT 0 CHECK (information_processing_score BETWEEN 0 AND 5),
    framework_behavior_score TINYINT UNSIGNED DEFAULT 0 CHECK (framework_behavior_score BETWEEN 0 AND 5), -- תוקן כאן
    management_and_organization_score TINYINT UNSIGNED DEFAULT 0 CHECK (management_and_organization_score BETWEEN 0 AND 5),
    teamwork_score TINYINT UNSIGNED DEFAULT 0 CHECK (teamwork_score BETWEEN 0 AND 5),
    maturity_score TINYINT UNSIGNED DEFAULT 0 CHECK (maturity_score BETWEEN 0 AND 5),

    placed_role_id INT(11) NOT NULL,
    placement_year INT(4),

    PRIMARY KEY (id),
    FOREIGN KEY (placed_role_id) REFERENCES role(id)
);