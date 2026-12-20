pipeline {
    agent any

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        AI_TOKEN = credentials('ai-token')
        VENV = "${WORKSPACE}/.venv"
    }

    stages {
        stage('Setup') {
            steps {
                sh '''
                    mkdir -p reports
                    rm -f reports/*.log reports/*.xml reports/*.md
                    python3 -m venv "$VENV"
                    . "$VENV/bin/activate"
                    pip install -q -r requirements.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    . "$VENV/bin/activate"
                    ruff check .
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . "$VENV/bin/activate"
                    status=0
                    python -m pytest --junitxml=reports/junit.xml --cov=app --cov-report=term > reports/pytest.log 2>&1 || status=$?
                    cat reports/pytest.log
                    exit $status
                '''
            }

            post {
                always {
                    junit allowEmptyResults: true,
                          testResults: 'reports/junit.xml'
                }
            }
        }

        stage('AI Review') {
            steps {
                sh '''
                    . "$VENV/bin/activate"
                    python ai/ai_review.py --base HEAD~1 --out reports/ai_review.md
                '''
            }
        }
    }

    post {
        failure {
            sh '''
                . "$VENV/bin/activate"
                python ai/ai_explain_failure.py reports/pytest.log --out reports/ai_failure_report.md || true
            '''
        }

        cleanup {
            archiveArtifacts artifacts: 'reports/*',
                             allowEmptyArchive: true
        }
    }
}