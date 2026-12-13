
pipeline {

    agent {
        label 'fa23-ai-053-linux'
    }

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {

        stage('Checkout') {
            steps {
                deleteDir()
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Job Name: $JOB_NAME"
                    echo "Build Number: $BUILD_NUMBER"
                    echo "Agent Name: $NODE_NAME"
                    echo "Workspace: $WORKSPACE"
                    python3 --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -r requirements.txt
                    .venv/bin/pip install pytest
                '''
            }
        }

        stage('Test') {
            steps {
                script {
                    def testResult = sh(
                        script: '.venv/bin/python -m pytest -v --junitxml=test-results.xml',
                        returnStatus: true
                    )

                    writeFile(
                        file: 'pytest-exit-code.txt',
                        text: "${testResult}"
                    )

                    if (testResult != 0) {
                        currentBuild.result = 'FAILURE'
                        echo 'Tests failed. Continuing reporting.'
                    }
                }
            }
        }

        stage('Generate Report') {
    steps {
        sh '.venv/bin/python send_report.py generate'
    }
}

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts(
                    artifacts: 'test-results.xml,testreport.json,pytest-exit-code.txt',
                    fingerprint: true
                )
            }
        }

       stage('Send Report') {
    steps {
        sh '.venv/bin/python send_report.py send'
    }
}
    }

    post {
        always {
            echo "Build Result: ${currentBuild.currentResult}"
        }
    }
}
