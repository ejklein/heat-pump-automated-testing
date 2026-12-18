pipeline {
    agent any

    triggers {
        cron('TZ=Europe/Berlin\n0 10 * * *')
        pollSCM('H/5 * * * *')
    }

    options {
        disableConcurrentBuilds()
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

        stage('Export Jama Test Runs') {
            steps {
                bat '"%PYTHON%" -u export_jama_testruns.py'
            }
        }

        stage('Simulate Test Results') {
            steps {
                bat '"%PYTHON%" -u simulate_test_results.py'
            }
        }

        stage('Publish Results to Jama') {
            steps {
                bat '"%PYTHON%" -u publish_jama_results.py'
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