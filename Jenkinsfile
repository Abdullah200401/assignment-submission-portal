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

        script {
            env.COMMIT_SHA = bat(
                returnStdout: true,
                script: '@git rev-parse HEAD'
            ).trim()
        }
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

        stage('Health Check') {
            steps {
                bat 'docker compose up -d --no-build --pull never --wait --wait-timeout 60 portal'

                bat 'curl.exe --fail --show-error --silent --max-time 10 -o NUL http://localhost:5000/'

                bat 'docker compose ps'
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

        success {
        withCredentials([usernamePassword(
            credentialsId: 'dockerhub-creds',
            usernameVariable: 'DOCKERHUB_USER',
            passwordVariable: 'DOCKERHUB_TOKEN'
        )]) {
            script {
                try {
                    bat '@powershell -NoProfile -Command "$env:DOCKERHUB_TOKEN | docker login --username $env:DOCKERHUB_USER --password-stdin; exit $LASTEXITCODE"'

                    bat 'docker tag assignment-portal:%IMAGE_TAG% %DOCKERHUB_USER%/assignment-portal:%COMMIT_SHA%'

                    retry(3) {
                        bat 'docker push %DOCKERHUB_USER%/assignment-portal:%COMMIT_SHA%'
                    }

                } finally {
                    bat returnStatus: true, script: '@docker logout'
                }
            }
        }
    }
}
}