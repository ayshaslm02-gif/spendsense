CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS students (
    id            UUID          PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name     VARCHAR(100)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    password_hash TEXT          NOT NULL,
    college       VARCHAR(150),
    created_at    TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ   NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS categories (
    id         SERIAL        PRIMARY KEY,
    name       VARCHAR(50)   NOT NULL UNIQUE,
    icon       VARCHAR(10),
    created_at TIMESTAMPTZ   NOT NULL DEFAULT NOW()
);

INSERT INTO categories (name, icon) VALUES
    ('Food',           '🍔'),
    ('Transport',      '🚌'),
    ('Books',          '📚'),
    ('Entertainment',  '🎬'),
    ('Health',         '💊'),
    ('Clothing',       '👗'),
    ('Utilities',      '💡'),
    ('Other',          '📦')
ON CONFLICT (name) DO NOTHING;

CREATE TABLE IF NOT EXISTS expenses (
    id            UUID          PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id    UUID          NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    category_id   INT           NOT NULL REFERENCES categories(id),
    amount        NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    description   TEXT,
    expense_date  DATE          NOT NULL DEFAULT CURRENT_DATE,
    created_at    TIMESTAMPTZ   NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_expenses_student_date
    ON expenses (student_id, expense_date DESC);

CREATE INDEX IF NOT EXISTS idx_expenses_category
    ON expenses (category_id);

CREATE TABLE IF NOT EXISTS budgets (
    id            SERIAL        PRIMARY KEY,
    student_id    UUID          NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    month         DATE          NOT NULL,
    amount        NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    created_at    TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ   NOT NULL DEFAULT NOW(),
    UNIQUE (student_id, month)
);

CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $func$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$func$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_students_updated_at
    BEFORE UPDATE ON students
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE OR REPLACE TRIGGER trg_budgets_updated_at
    BEFORE UPDATE ON budgets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE OR REPLACE VIEW vw_monthly_summary AS
SELECT
    s.id                                        AS student_id,
    s.full_name,
    DATE_TRUNC('month', e.expense_date)::DATE   AS month,
    SUM(e.amount)                               AS total_spent,
    COUNT(e.id)                                 AS total_transactions
FROM expenses e
JOIN students s ON s.id = e.student_id
GROUP BY s.id, s.full_name, DATE_TRUNC('month', e.expense_date);

CREATE OR REPLACE VIEW vw_budget_status AS
SELECT
    b.student_id,
    s.full_name,
    b.month,
    b.amount                                    AS budget,
    COALESCE(SUM(e.amount), 0)                  AS spent,
    b.amount - COALESCE(SUM(e.amount), 0)       AS remaining,
    ROUND(COALESCE(SUM(e.amount), 0) / b.amount * 100, 2) AS used_pct
FROM budgets b
JOIN students s ON s.id = b.student_id
LEFT JOIN expenses e
    ON e.student_id = b.student_id
    AND DATE_TRUNC('month', e.expense_date) = b.month
GROUP BY b.student_id, s.full_name, b.month, b.amount;

CREATE OR REPLACE VIEW vw_category_breakdown AS
SELECT
    e.student_id,
    s.full_name,
    DATE_TRUNC('month', e.expense_date)::DATE   AS month,
    c.name                                      AS category,
    c.icon,
    SUM(e.amount)                               AS total,
    COUNT(e.id)                                 AS transactions
FROM expenses e
JOIN students s   ON s.id = e.student_id
JOIN categories c ON c.id = e.category_id
GROUP BY e.student_id, s.full_name,
         DATE_TRUNC('month', e.expense_date), c.name, c.icon;
