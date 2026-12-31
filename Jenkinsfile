pipeline {
    agent {
        label 'selenium-windows'
    }

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        skipStagesAfterUnstable()
    }

    triggers {
        githubPush()
    }

    environment {
        IMAGE_TAG = "${BUILD_NUMBER}"
        COMPOSE_PROJECT_NAME = "lab_mid"
    }

    stages {

        stage('Checkout') {
            steps {
                deleteDir()
                checkout scm
            }
        }

        stage('Docker Check') {
            steps {
                bat 'docker version'
                bat 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                bat 'docker build -t assignment-portal:%IMAGE_TAG% .'
                bat 'if not exist test-results mkdir test-results'
            }
        }

        stage('Test with Docker') {
            steps {
                bat 'docker run --rm -v "%WORKSPACE%\\test-results:/reports" assignment-portal:%IMAGE_TAG% python -m pytest -v -o addopts= --junitxml=/reports/docker.xml'
            }
        }

        stage('Test with Compose') {
            steps {
                bat 'docker compose run --rm --no-deps -v "%WORKSPACE%\\test-results:/reports" tests python -m pytest -v -o addopts= --junitxml=/reports/compose.xml'
            }
        }

        stage('Deploy') {
            steps {
                bat 'docker compose up -d --no-build --pull never portal'
                bat 'docker compose ps'
            }
        }
    }

    post {
        always {
            junit testResults: 'test-results/*.xml',
                  allowEmptyResults: true
        }
    }
}