BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "t_pacient" (
	"id"	INTEGER,
	"fio_rus"	TEXT NOT NULL,
	"sex"	TEXT,
	"birthday"	TEXT,
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "t_alt_name" (
	"id"	INTEGER,
	"id_pacient"	INTEGER NOT NULL,
	"name"	TEXT NOT NULL,
	FOREIGN KEY("id_pacient") REFERENCES "t_pacient"("id"),
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "t_study_date" (
	"id"	INTEGER,
	"id_pacient"	INTEGER NOT NULL,
	"study_date"	TEXT NOT NULL,
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "t_study_num" (
	"id"	INTEGER,
	"id_study_date"	INTEGER NOT NULL,
	"study_num"	INTEGER NOT NULL,
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "t_study_type" (
	"id"	INTEGER,
	"id_study_num"	INTEGER NOT NULL,
	"study_type"	TEXT,
	FOREIGN KEY("id_study_num") REFERENCES "t_study_num"("id"),
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "file_dicom" (
	"id"	INTEGER,
	"id_study_type"	INTEGER NOT NULL,
	"name"	TEXT NOT NULL,
	"hash"	TEXT NOT NULL,
	FOREIGN KEY("id_study_type") REFERENCES "t_study_type"("id"),
	PRIMARY KEY("id")
);
CREATE INDEX IF NOT EXISTS "i_study_date" ON "t_study_date" (
	"id_pacient"
);
CREATE INDEX IF NOT EXISTS "i_alt_name" ON "t_alt_name" (
	"id_pacient"
);
CREATE INDEX IF NOT EXISTS "i_pacient" ON "t_pacient" (
	"fio_rus",
	"birthday"
);
CREATE INDEX IF NOT EXISTS "i_study_num" ON "t_study_num" (
	"id_study_date"
);
CREATE INDEX IF NOT EXISTS "i_study_type" ON "t_study_type" (
	"id_study_num"
);
CREATE INDEX IF NOT EXISTS "i_file_dicom" ON "file_dicom" (
	"hash",
	"id_study_type"
);
COMMIT;
