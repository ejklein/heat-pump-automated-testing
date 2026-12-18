
pipeline {
    agent any

    triggers {
        cron('TZ=Europe/Berlin\n0 10 * * *')
        pollSCM('H/5 * * * *')
    }

    options {
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(
            name: 'DEMO_MODE',
            defaultValue: false,
            description: 'Enable manual confirmation between demo stages'
        )
    }

    environment {
        PYTHON = 'C:/Users/EvaKlein/AppData/Local/Programs/Python/Python313/python.exe'
    }

    stages {

        stage('Install Dependencies') {
            steps {
                bat '"%PYTHON%" -m pip install -r requirements.txt'
            }
        }

        stage('Detect & Synchronize') {
            steps {
                bat '"%PYTHON%" -u synchronize_jama_testruns.py'

                script {
                    if (params.DEMO_MODE) {
                        input(
                            message: 'Test Runs synchronized. Review NOT_RUN status in Jama.',
                            ok: 'Start Automated Tests'
                        )
                    }
                }
            }
        }

        stage('Execute Automated Tests') {
            steps {
                bat '"%PYTHON%" -u export_jama_testruns.py'
                bat '"%PYTHON%" -u simulate_test_results.py'
                bat '"%PYTHON%" -u publish_jama_results.py'

                script {
                    if (params.DEMO_MODE) {
                        input(
                            message: 'Tests are in progress. Review INPROGRESS status in Jama.',
                            ok: 'Complete Tests'
                        )
                    } else {
                        sleep time: 30, unit: 'SECONDS'
                    }
                }
            }
        }

        stage('Publish Verification Results') {
            steps {
                bat '"%PYTHON%" -u complete_jama_testruns.py'
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'test_runs.json,execution_results.json',
                             allowEmptyArchive: true
        }
    }
}

