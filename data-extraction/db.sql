CREATE TABLE budget_entities (
    identifier CHAR(6) UNIQUE
);

CREATE TABLE budget_entities_titles (
    id INT PRIMARY KEY,
    identifier CHAR(6) REFERENCES budget_entities(identifier),
    year INT,
    file VARCHAR(256)
);