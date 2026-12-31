pipeline {
    agent {
        label 'selenium-windows'
    }

    options {
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()
    }

    stages {
        stage('Docker Check') {
            steps {
                bat 'docker version'
                bat 'docker compose version'
            }
        }
    }
}