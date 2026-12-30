pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        stage('Install Dependencies') {
            steps {
                bat 'python -m venv venv'
                bat 'venv\\Scripts\\python -m pip install --upgrade pip'
                bat 'venv\\Scripts\\pip install -r requirements.txt'
            }
        }
        stage('Run Tests') {
            steps {
                bat 'venv\\Scripts\\python -m pytest -v'
            }
        }
        stage('Build Docker Image') {
            steps {
                bat 'docker build -t smart-energy-platform:%BUILD_NUMBER% .'
            }
        }
    }

    post {
        success { echo 'Pipeline passed: tests OK and Docker image built.' }
        failure { echo 'Pipeline failed. Check the stage logs.' }
    }
}