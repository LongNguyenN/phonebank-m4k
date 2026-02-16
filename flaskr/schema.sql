DROP TABLE IF EXISTS user_account;
DROP TABLE IF EXISTS phonebank_calls;
DROP TABLE IF EXISTS contacts;
DROP TABLE IF EXISTS volunteer;

CREATE TABLE user_account (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(150) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE volunteer (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(150) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  role ENUM('volunteer', 'admin') NOT NULL DEFAULT 'volunteer',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE contacts (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,

  first_name VARCHAR(100) NOT NULL,
  last_name  VARCHAR(100) NOT NULL,

  phone VARCHAR(20) NOT NULL,
  email VARCHAR(254),

  address_line1 VARCHAR(200),
  city  VARCHAR(100),
  state CHAR(2),
  zip_code VARCHAR(10),

  status ENUM(
    'uncalled',
    'called',
    'wrong_number',
    'no_answer',
    'do_not_call'
  ) NOT NULL DEFAULT 'uncalled',

  assigned_to INT UNSIGNED NULL,

  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, 
  INDEX idx_assigned_to (assigned_to),

  CONSTRAINT fk_assigned_volunteer
    FOREIGN KEY (assigned_to)
    REFERENCES volunteer(id)
    ON DELETE SET NULL

) ENGINE=InnoDB;

CREATE TABLE phonebank_calls (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,

  contact_id INT UNSIGNED NOT NULL,
  volunteer_id INT UNSIGNED NOT NULL,

  call_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

  result ENUM(
    'completed',
    'no_answer',
    'voicemail',
    'wrong_number',
    'refused'
  ) NOT NULL,

  notes TEXT,

  CONSTRAINT fk_call_contact
    FOREIGN KEY (contact_id)
    REFERENCES contacts (id)
    ON DELETE CASCADE,

  CONSTRAINT fk_call_volunteer
    FOREIGN KEY (volunteer_id)
    REFERENCES volunteer (id)
    ON DELETE CASCADE
) ENGINE=InnoDB;


